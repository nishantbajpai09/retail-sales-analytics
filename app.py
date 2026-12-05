import io
from datetime import date
import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Retail Sales Analytics", page_icon="📊", layout="wide")

# ----------------------------- Styling ---------------------------------------
st.markdown("""
<style>
    .block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {background:#f7f9fc; border:1px solid #e6eaf0;
        padding:14px 16px; border-radius:12px;}
    .small-note {color:#687386;font-size:0.88rem;}
    h1,h2,h3 {letter-spacing:-0.02em;}
</style>
""", unsafe_allow_html=True)

st.title("Retail Sales Analytics")
st.caption("A practical business dashboard for exploring sales, products, customers and data quality.")
st.markdown("---")

REQUIRED = ["Order_ID","Order_Date","Customer_ID","City","Sales_Channel","Product",
            "Category","Quantity","Unit_Price","Discount","Payment_Mode","Order_Status"]

@st.cache_data
def load_sample():
    return pd.read_csv("data/sample_sales_data.csv")

def normalize_columns(frame):
    frame = frame.copy()
    frame.columns = [str(c).strip().replace(" ", "_") for c in frame.columns]
    return frame

def prepare_data(frame):
    frame = normalize_columns(frame)
    missing = [c for c in REQUIRED if c not in frame.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    frame = frame[REQUIRED].copy()
    frame["Order_Date"] = pd.to_datetime(frame["Order_Date"], errors="coerce")
    for col in ["Quantity","Unit_Price","Discount"]:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    for col in ["Order_ID","Customer_ID","City","Sales_Channel","Product","Category","Payment_Mode","Order_Status"]:
        frame[col] = frame[col].astype("string").str.strip()
    frame["Discount"] = frame["Discount"].fillna(0)
    frame["Revenue"] = frame["Quantity"] * frame["Unit_Price"] * (1-frame["Discount"])
    frame["Gross_Sales"] = frame["Quantity"] * frame["Unit_Price"]
    frame["Month"] = frame["Order_Date"].dt.to_period("M").astype(str)
    frame["Year"] = frame["Order_Date"].dt.year
    return frame

with st.sidebar:
    st.header("Data & filters")
    uploaded = st.file_uploader("Upload your sales CSV", type=["csv"])
    if uploaded:
        try:
            raw = pd.read_csv(uploaded)
            st.success(f"Uploaded {len(raw):,} rows")
        except Exception as e:
            st.error(f"Could not read file: {e}")
            raw = load_sample()
    else:
        raw = load_sample()
        st.info("Using the included sample dataset.")
    try:
        data = prepare_data(raw)
    except Exception as e:
        st.error(str(e))
        st.stop()

    valid_dates = data["Order_Date"].dropna()
    if valid_dates.empty:
        st.error("No valid dates found in Order_Date.")
        st.stop()
    min_date, max_date = valid_dates.min().date(), valid_dates.max().date()
    date_range = st.date_input("Order date range", value=(min_date,max_date),
                               min_value=min_date,max_value=max_date)
    cities = sorted(data["City"].dropna().unique().tolist())
    categories = sorted(data["Category"].dropna().unique().tolist())
    channels = sorted(data["Sales_Channel"].dropna().unique().tolist())
    selected_cities = st.multiselect("City", cities, default=cities)
    selected_categories = st.multiselect("Category", categories, default=categories)
    selected_channels = st.multiselect("Sales channel", channels, default=channels)
    statuses = sorted(data["Order_Status"].dropna().unique().tolist())
    selected_statuses = st.multiselect("Order status", statuses, default=["Delivered"] if "Delivered" in statuses else statuses)
    st.markdown("---")
    st.caption("Revenue is calculated after discount. By default, KPIs include delivered orders only.")

if isinstance(date_range, tuple) and len(date_range)==2:
    start_date,end_date=date_range
else:
    start_date,end_date=min_date,max_date

filtered = data[
    data["Order_Date"].dt.date.between(start_date,end_date) &
    data["City"].isin(selected_cities) &
    data["Category"].isin(selected_categories) &
    data["Sales_Channel"].isin(selected_channels) &
    data["Order_Status"].isin(selected_statuses)
].copy()

if filtered.empty:
    st.warning("No records match the selected filters. Change a filter to continue.")
    st.stop()

delivered = filtered[filtered["Order_Status"].str.lower()=="delivered"].copy()
kpi_data = delivered if not delivered.empty else filtered
revenue = kpi_data["Revenue"].sum()
orders = kpi_data["Order_ID"].nunique()
units = kpi_data["Quantity"].sum()
customers = kpi_data["Customer_ID"].nunique()
aov = revenue/orders if orders else 0

tabs = st.tabs(["Overview","Products","Customers & Geography","Data Quality","Explore & Export"])

with tabs[0]:
    st.subheader("Business overview")
    c1,c2,c3,c4,c5=st.columns(5)
    c1.metric("Net revenue",f"₹{revenue:,.0f}")
    c2.metric("Orders",f"{orders:,}")
    c3.metric("Units sold",f"{units:,.0f}")
    c4.metric("Customers",f"{customers:,}")
    c5.metric("Average order value",f"₹{aov:,.0f}")
    st.markdown("<div class='small-note'>KPIs use delivered orders when available; charts reflect the selected filters.</div>",unsafe_allow_html=True)
    monthly=kpi_data.groupby("Month",as_index=False).agg(Revenue=("Revenue","sum"),Orders=("Order_ID","nunique"))
    left,right=st.columns([1.7,1])
    with left:
        st.plotly_chart(px.line(monthly,x="Month",y="Revenue",markers=True,title="Monthly net revenue",
                                labels={"Month":"Month","Revenue":"Revenue (₹)"}),use_container_width=True)
    with right:
        status=filtered["Order_Status"].value_counts().rename_axis("Status").reset_index(name="Orders")
        st.plotly_chart(px.pie(status,names="Status",values="Orders",hole=.55,title="Order status mix"),use_container_width=True)
    left,right=st.columns(2)
    with left:
        city_rev=kpi_data.groupby("City",as_index=False)["Revenue"].sum().sort_values("Revenue",ascending=False)
        st.plotly_chart(px.bar(city_rev,x="City",y="Revenue",title="Revenue by city"),use_container_width=True)
    with right:
        channel=kpi_data.groupby("Sales_Channel",as_index=False)["Revenue"].sum()
        st.plotly_chart(px.bar(channel,x="Sales_Channel",y="Revenue",title="Revenue by sales channel"),use_container_width=True)
    st.subheader("Quick business observations")
    best_city=city_rev.iloc[0]
    best_month=monthly.sort_values("Revenue",ascending=False).iloc[0]
    best_channel=channel.sort_values("Revenue",ascending=False).iloc[0]
    st.write(f"- **Top city:** {best_city['City']} generated ₹{best_city['Revenue']:,.0f} in net revenue.")
    st.write(f"- **Best month:** {best_month['Month']} generated ₹{best_month['Revenue']:,.0f}.")
    st.write(f"- **Leading channel:** {best_channel['Sales_Channel']} contributed ₹{best_channel['Revenue']:,.0f}.")

with tabs[1]:
    st.subheader("Product performance")
    product_perf=kpi_data.groupby(["Product","Category"],as_index=False).agg(
        Revenue=("Revenue","sum"),Units=("Quantity","sum"),Orders=("Order_ID","nunique"))
    product_perf=product_perf.sort_values("Revenue",ascending=False)
    left,right=st.columns(2)
    with left:
        st.plotly_chart(px.bar(product_perf.head(10),x="Revenue",y="Product",orientation="h",
                               title="Top 10 products by revenue",hover_data=["Units","Orders"]),use_container_width=True)
    with right:
        cat=product_perf.groupby("Category",as_index=False)["Revenue"].sum()
        st.plotly_chart(px.pie(cat,names="Category",values="Revenue",hole=.5,title="Revenue share by category"),use_container_width=True)
    st.dataframe(product_perf, use_container_width=True, hide_index=True)

with tabs[2]:
    st.subheader("Customer and geography")
    customer_perf=kpi_data.groupby("Customer_ID",as_index=False).agg(
        Orders=("Order_ID","nunique"),Revenue=("Revenue","sum"),Units=("Quantity","sum"))
    customer_perf=customer_perf.sort_values("Revenue",ascending=False)
    x,y=st.columns(2)
    x.metric("Unique customers",f"{customer_perf['Customer_ID'].nunique():,}")
    y.metric("Repeat customers",f"{(customer_perf['Orders']>1).sum():,}")
    st.plotly_chart(px.bar(customer_perf.head(15),x="Customer_ID",y="Revenue",
                           title="Top 15 customers by revenue"),use_container_width=True)
    city_table=kpi_data.groupby("City",as_index=False).agg(
        Revenue=("Revenue","sum"),Orders=("Order_ID","nunique"),Customers=("Customer_ID","nunique"))
    st.dataframe(city_table.sort_values("Revenue",ascending=False),use_container_width=True,hide_index=True)

with tabs[3]:
    st.subheader("Data quality checks")
    quality=[]
    for col in REQUIRED:
        quality.append({"Column":col,"Missing values":int(data[col].isna().sum()),
                        "Missing %":round(data[col].isna().mean()*100,2),
                        "Distinct values":int(data[col].nunique(dropna=True))})
    quality_df=pd.DataFrame(quality)
    dupes=int(data["Order_ID"].duplicated().sum())
    invalid_dates=int(data["Order_Date"].isna().sum())
    invalid_qty=int((data["Quantity"].isna() | (data["Quantity"]<=0)).sum())
    invalid_price=int((data["Unit_Price"].isna() | (data["Unit_Price"]<0)).sum())
    d1,d2,d3,d4=st.columns(4)
    d1.metric("Duplicate order IDs",f"{dupes:,}")
    d2.metric("Invalid dates",f"{invalid_dates:,}")
    d3.metric("Invalid quantities",f"{invalid_qty:,}")
    d4.metric("Invalid prices",f"{invalid_price:,}")
    st.dataframe(quality_df,use_container_width=True,hide_index=True)
    st.markdown("**Cleaning rules applied**")
    st.write("- Column names are standardized and text fields are trimmed.")
    st.write("- Dates and numeric columns are parsed safely; invalid values remain visible for review.")
    st.write("- Missing discounts are treated as 0%; revenue is recalculated after discount.")
    st.write("- The dashboard does not silently remove duplicate orders or invalid rows.")

with tabs[4]:
    st.subheader("Explore filtered transactions")
    st.write(f"Showing **{len(filtered):,}** matching rows.")
    search=st.text_input("Search order, customer, product or city")
    view=filtered.copy()
    if search.strip():
        mask=view.astype(str).apply(lambda col:col.str.contains(search.strip(),case=False,na=False)).any(axis=1)
        view=view[mask]
    st.dataframe(view,use_container_width=True,hide_index=True)
    csv_bytes=view.to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered CSV",csv_bytes,"filtered_sales_data.csv","text/csv")
    excel_buffer=io.BytesIO()
    with pd.ExcelWriter(excel_buffer,engine="openpyxl") as writer:
        view.to_excel(writer,index=False,sheet_name="Filtered Data")
        quality_df=pd.DataFrame([{"Rows in filtered view":len(view),"Revenue":view["Revenue"].sum()}])
        quality_df.to_excel(writer,index=False,sheet_name="Summary")
    st.download_button("Download Excel report",excel_buffer.getvalue(),"sales_analytics_report.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

st.markdown("---")
st.caption("Retail Sales Analytics • Built with Python, Pandas, Streamlit and Plotly • Rule-based observations, no chatbot or AI-generated answers.")
