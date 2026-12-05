-- IKEA Gifting Customer Analytics
-- PostgreSQL starter script.
-- Import BOTH source CSV files into ikea_raw with columns stored as text where needed.
-- Use pgAdmin's Import/Export tool or \copy. Keep raw source data unchanged.

CREATE TABLE IF NOT EXISTS ikea_raw (
    invoice       TEXT,
    stock_code    TEXT,
    description   TEXT,
    quantity      NUMERIC,
    invoice_date  TEXT,
    price         NUMERIC,
    customer_id   TEXT,
    country       TEXT
);

-- After importing both files into ikea_raw, create a deduplicated sales view.
-- The source date format is DD-MM-YYYY HH:MI.
CREATE OR REPLACE VIEW ikea_clean_sales AS
WITH parsed AS (
    SELECT DISTINCT
        TRIM(invoice) AS invoice,
        TRIM(stock_code) AS stock_code,
        NULLIF(TRIM(description), '') AS description,
        quantity,
        TO_TIMESTAMP(invoice_date, 'DD-MM-YYYY HH24:MI') AS invoice_datetime,
        price,
        NULLIF(TRIM(customer_id), '')::NUMERIC AS customer_id,
        TRIM(country) AS country
    FROM ikea_raw
    WHERE invoice_date IS NOT NULL
),
valid_sales AS (
    SELECT *
    FROM parsed
    WHERE invoice_datetime IS NOT NULL
      AND invoice NOT ILIKE 'C%'
      AND customer_id IS NOT NULL
      AND quantity > 0
      AND price > 0
)
SELECT
    invoice,
    stock_code,
    description,
    quantity,
    invoice_datetime,
    price,
    customer_id,
    country,
    ROUND(quantity * price, 2) AS revenue
FROM valid_sales;

-- Quick validation checks:
-- SELECT COUNT(*) FROM ikea_raw;
-- SELECT COUNT(*) FROM ikea_clean_sales;
-- SELECT COUNT(DISTINCT customer_id) FROM ikea_clean_sales;
-- SELECT country, ROUND(SUM(revenue), 2) AS revenue
-- FROM ikea_clean_sales GROUP BY country ORDER BY revenue DESC;
