"""
IKEA Gifting Customer Analytics
Reproducible cleaning, RFM segmentation, and 90-day inactivity flag.

Place the two source CSV files in data/raw/:
- online_retail_II page 1.csv
- online_retail_II page 2.csv

Run from the project root:
    python python/ikea_rfm_analysis.py

Outputs are written to data/processed/. Raw source data is not included in GitHub.
"""
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "data" / "processed"
FILES = [
    RAW_DIR / "online_retail_II page 1.csv",
    RAW_DIR / "online_retail_II page 2.csv",
]

def load_and_clean():
    missing = [str(p) for p in FILES if not p.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing source file(s): " + ", ".join(missing) +
            "\nCreate data/raw/ and place both original CSV files there."
        )

    parts = [pd.read_csv(p, encoding="latin1") for p in FILES]
    data = pd.concat(parts, ignore_index=True)
    data.columns = [c.strip() for c in data.columns]

    required = ["Invoice", "StockCode", "Description", "Quantity",
                "InvoiceDate", "Price", "Customer ID", "Country"]
    absent = [c for c in required if c not in data.columns]
    if absent:
        raise ValueError(f"Required columns missing: {absent}")

    data["Invoice"] = data["Invoice"].astype("string").str.strip()
    data["StockCode"] = data["StockCode"].astype("string").str.strip()
    data["Description"] = data["Description"].astype("string").str.strip()
    data["Country"] = data["Country"].astype("string").str.strip()
    data["Quantity"] = pd.to_numeric(data["Quantity"], errors="coerce")
    data["Price"] = pd.to_numeric(data["Price"], errors="coerce")
    data["InvoiceDate"] = pd.to_datetime(
        data["InvoiceDate"], format="%d-%m-%Y %H:%M", errors="coerce"
    )
    data["Customer ID"] = pd.to_numeric(data["Customer ID"], errors="coerce")

    # Remove exact duplicate rows across both source files.
    data = data.drop_duplicates()
    # Exclude invalid dates and cancelled invoices (invoice numbers starting C).
    data = data[data["InvoiceDate"].notna()]
    data = data[~data["Invoice"].str.upper().str.startswith("C", na=False)]
    # Customer-level analysis requires a known customer ID.
    data = data[data["Customer ID"].notna()]
    # Exclude non-positive quantities/prices from sales-value analysis.
    data = data[(data["Quantity"] > 0) & (data["Price"] > 0)].copy()

    data["Customer ID"] = data["Customer ID"].astype("int64")
    data["Revenue"] = (data["Quantity"] * data["Price"]).round(2)
    return data

def build_rfm(data):
    snapshot_date = data["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)
    rfm = data.groupby("Customer ID").agg(
        LastPurchaseDate=("InvoiceDate", "max"),
        Frequency=("Invoice", "nunique"),
        Monetary=("Revenue", "sum"),
        Country=("Country", lambda s: s.mode().iloc[0] if not s.mode().empty
                else (s.dropna().iloc[0] if s.notna().any() else "Unknown")),
    ).reset_index()

    rfm["Recency"] = (
        snapshot_date - rfm["LastPurchaseDate"].dt.normalize()
    ).dt.days
    rfm["Monetary"] = rfm["Monetary"].round(2)
    rfm["Churn90D"] = rfm["Recency"] > 90

    def quintile_score(series, reverse=False):
        score = np.ceil(series.rank(method="average", pct=True) * 5).clip(1, 5).astype(int)
        return 6 - score if reverse else score

    # Higher R score means a more recent purchase; higher F/M means more frequency/value.
    rfm["R_Score"] = quintile_score(rfm["Recency"], reverse=True)
    rfm["F_Score"] = quintile_score(rfm["Frequency"])
    rfm["M_Score"] = quintile_score(rfm["Monetary"])

    def segment(row):
        r, f, m = row["R_Score"], row["F_Score"], row["M_Score"]
        if r >= 4 and f >= 4 and m >= 4:
            return "Champions"
        if r >= 3 and f >= 3:
            return "Loyal"
        if r <= 2 and f >= 3 and m >= 3:
            return "At Risk"
        if r >= 4 and f <= 2:
            return "New"
        if r <= 2 and f <= 2:
            return "Lost"
        return "Needs Attention"

    rfm["Segment"] = rfm.apply(segment, axis=1)
    rfm["SnapshotDate"] = snapshot_date.date().isoformat()
    return rfm

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cleaned = load_and_clean()
    rfm = build_rfm(cleaned)
    cleaned.to_csv(OUT_DIR / "cleaned_transactions.csv", index=False)
    rfm.to_csv(OUT_DIR / "customer_rfm_segments.csv", index=False)
    print(f"Cleaned transactions: {len(cleaned):,}")
    print(f"Customers analysed: {rfm['Customer ID'].nunique():,}")
    print(f"90-day inactivity flag: {int(rfm['Churn90D'].sum()):,} customers")
    print("\nSegment counts:")
    print(rfm["Segment"].value_counts().to_string())
    print(f"\nOutputs saved to: {OUT_DIR}")

if __name__ == "__main__":
    main()
