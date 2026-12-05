# Retail Sales Analytics Dashboard

A complete, locally runnable data analytics project. It is a business dashboard, **not an AI chatbot**.

## Features
- Upload your own sales CSV and validate required columns
- Filter by date, city, category, sales channel and order status
- Revenue, orders, units, customers and average order value KPIs
- Monthly revenue trends, order-status mix, city and channel analysis
- Product/category performance and top-customer analysis
- Data-quality checks for missing values, duplicates, invalid dates, quantities and prices
- Search transactions and export filtered data to CSV or Excel
- Included realistic sample dataset for immediate testing
- Rule-based business observations; no AI service or API key required

## Run on macOS

Open Terminal and move into this folder:

```bash
cd retail_sales_analytics
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will open the dashboard in your browser (usually http://localhost:8501).

## CSV format
Your CSV should contain these columns (case-sensitive after spaces are converted to underscores):

`Order_ID, Order_Date, Customer_ID, City, Sales_Channel, Product, Category, Quantity, Unit_Price, Discount, Payment_Mode, Order_Status`

- `Order_Date`: date such as `2025-04-30`
- `Quantity`: positive number
- `Unit_Price`: numeric price in INR
- `Discount`: decimal fraction, e.g. `0.10` for 10%
- `Order_Status`: use values such as `Delivered`, `Returned`, `Cancelled`

## Revenue logic
`Revenue = Quantity × Unit_Price × (1 − Discount)`

The main KPI cards use delivered orders when any delivered orders are present in the current filtered selection. Other charts use the selected statuses, as labelled in the app.

## Project structure
```
retail_sales_analytics/
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── sample_sales_data.csv
```

## Suggested portfolio description
**Retail Sales Analytics Dashboard | Python, Pandas, Streamlit, Plotly**
Built an interactive sales analytics dashboard to evaluate revenue trends, product performance, customer behaviour and city/channel contribution. Added CSV upload, multi-dimensional filters, data-quality checks, transaction search and CSV/Excel exports.
