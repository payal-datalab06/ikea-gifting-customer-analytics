# IKEA Gifting Customer Analytics

A portfolio case study exploring customer purchasing behaviour, customer value, RFM segments, and a fixed 90-day inactivity flag using the Online Retail II transaction dataset.

> **Portfolio transparency:** The repository includes reproducible analysis code and sample outputs. The full raw dataset is not committed because it is large. The analysis script should be run against both original CSV files to reproduce the full outputs. Dashboard figures should be checked against the outputs before final publication.

## Business problem

The project brief describes an online gifting and home-decor retailer that wants to understand which customers contribute the most revenue, which customers may be disengaging, and how marketing and retention actions can be tailored by segment.

## Questions explored

- Which customers generate the most value?
- How are customers distributed across RFM segments?
- Which customers have had no recorded purchase in the trailing 90 days?
- How does revenue vary by country and over time?
- What retention actions could be considered for different segments?

## Tools

- **SQL / PostgreSQL:** deduplication, transaction filtering, revenue calculation, and validation queries.
- **Python / pandas:** data cleaning, customer-level RFM metrics, quintile scoring, customer segments, and a 90-day inactivity flag.
- **Power BI:** dashboarding and communicating business findings.
- **GitHub:** version control and portfolio presentation.

## Dataset

Source: Online Retail II, covering transactions from December 2009 to December 2011. The two source files supplied for this project contain 1,067,371 rows in total.

Expected source columns: `Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `Price`, `Customer ID`, and `Country`.

The full source files are intentionally not included in this repository. Keep them in `data/raw/` locally and run the analysis script.

## Data preparation

The Python script:
1. Combines the two source CSV files.
2. Removes exact duplicate rows.
3. Parses `InvoiceDate` using the source format `DD-MM-YYYY HH:MM`.
4. Excludes cancelled invoices whose invoice number starts with `C`.
5. Excludes rows without a customer ID for customer-level analysis.
6. Excludes non-positive quantities or prices for sales-value analysis.
7. Calculates line revenue as `Quantity × Price`.

These are explicit analytical choices. They can change totals compared with a dashboard built using different filters, so validate figures before reporting them.

## RFM methodology

- **Recency:** days since the customer's latest purchase, measured from one day after the maximum transaction date.
- **Frequency:** number of distinct invoices per customer.
- **Monetary:** total revenue per customer.
- **Churn90D:** flagged `True` when Recency is greater than 90 days. This is a fixed inactivity rule, not a predictive churn model.
- **Scores:** quintile-style scores from 1 to 5. Higher R scores indicate more recent purchasing; higher F and M scores indicate higher frequency and monetary value.
- **Segments:** Champions, Loyal, At Risk, New, Lost, and Needs Attention, assigned using the rules in `python/ikea_rfm_analysis.py`.

Segment definitions are an interpretable rule-based approach and should be reviewed against the business requirements before presenting final recommendations.

## Repository structure

```text
ikea-gifting-customer-analytics/
├── README.md
├── data/
│   ├── cleaned_transactions_sample.csv
│   └── customer_rfm_segments.csv
├── sql/
│   └── 01_cleaning_and_validation.sql
├── python/
│   └── ikea_rfm_analysis.py
├── notebooks/
├── dashboard/
├── screenshots/
└── docs/
```

`cleaned_transactions_sample.csv` is a small preview sample for GitHub. `customer_rfm_segments.csv` contains the customer-level output generated from the full supplied dataset using the documented rules. The complete cleaned transaction output is generated locally by the script and is not intended to be committed if it exceeds GitHub's file limits.

## Run the Python analysis

1. Create `data/raw/`.
2. Put both original CSV files in `data/raw/` using these exact names:
   - `online_retail_II page 1.csv`
   - `online_retail_II page 2.csv`
3. Install dependencies: `pip install pandas numpy`
4. Run: `python python/ikea_rfm_analysis.py`
5. The script writes `data/processed/cleaned_transactions.csv` and `data/processed/customer_rfm_segments.csv`.

## Dashboard and findings

Add the exported dashboard PDF or screenshots to `dashboard/` or `screenshots/`. Before writing final business findings, compare the dashboard's displayed figures with the reproducible analysis outputs. Do not claim a predictive churn model was built; the current approach uses a fixed 90-day inactivity threshold.

## Limitations

- The analysis reflects historical transactions and does not establish why a customer stopped purchasing.
- A 90-day inactivity flag is a simple business rule, not a statistically validated prediction.
- Customer-level totals depend on the cleaning and filtering rules described above.
- Any recommended actions are hypotheses to test, not proven campaign outcomes.
