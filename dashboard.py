import streamlit as st
import pandas as pd

# Page configuration
st.set_page_config(page_title="Big Shop Sales Dashboard", layout="wide")

# Title
st.title("📊 Big Shop Sales Interactive Dashboard")
st.markdown("Use the sidebar to filter data and calculate total sales.")

# --- DATA LOADING AND CLEANING ---
@st.cache_data
def load_data():
    # Load the CSV
    df = pd.read_csv("Big_Shop_Sales.csv")
    
    # Cleaning column names (removing leading/trailing spaces)
    df.columns = df.columns.str.strip()
    
    # Clean Currency Columns (Remove ₹ and commas)
    def clean_currency(value):
        if isinstance(value, str):
            return float(value.replace('₹', '').replace(',', '').strip())
        return value

    df['Item Cost'] = df['Item Cost'].apply(clean_currency)
    df['No.Items'] = df['No.Items'].apply(clean_currency)
    # Ensure numeric types (IMPORTANT)
    df['Item Cost'] = pd.to_numeric(df['Item Cost'], errors='coerce')
    df['No.Items'] = pd.to_numeric(df['No.Items'], errors='coerce')
    
    # Calculate Total Sales for each row
    df['Total Sales'] = df['Item Cost'] * df['No.Items']
    
    # Convert Date to datetime objects
    df['Date'] = pd.to_datetime(df['Date'], dayfirst=True)
   
    
    return df

try:
    df = load_data()

    # --- SIDEBAR FILTERS ---
    st.sidebar.header("Filter Options")

    # Salesperson Filter
    salesperson_list = ["All"] + sorted(df['Salesperson'].dropna().astype(str).unique().tolist())
    selected_salesperson = st.sidebar.selectbox("Select Salesperson", salesperson_list)

    # Product Filter
    product_list = ["All"] + sorted(df['Product'].dropna().astype(str).unique().tolist())
    selected_product = st.sidebar.selectbox("Select Product", product_list)

    # Region Filter
    region_list = ["All"] + sorted(df['Region'].dropna().astype(str).unique().tolist())
    selected_region = st.sidebar.selectbox("Select Region", region_list)

    # Customer Filter
    customer_list = ["All"] + sorted(df['Customer'].dropna().astype(str).unique().tolist())
    selected_customer = st.sidebar.selectbox("Select Customer", customer_list)

    # --- FILTER LOGIC ---
    filtered_df = df.copy()

    if selected_salesperson != "All":
        filtered_df = filtered_df[filtered_df['Salesperson'] == selected_salesperson]
    
    if selected_product != "All":
        filtered_df = filtered_df[filtered_df['Product'] == selected_product]

    if selected_region != "All":
        filtered_df = filtered_df[filtered_df['Region'] == selected_region]

    if selected_customer != "All":
        filtered_df = filtered_df[filtered_df['Customer'] == selected_customer]

    # --- DASHBOARD LAYOUT ---
    
    # KPI Metrics
    total_sales_value = filtered_df['Total Sales'].sum()
    total_items_sold = filtered_df['No.Items'].sum()
    avg_order_value = filtered_df['Total Sales'].mean() if not filtered_df.empty else 0

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Sales Amount", f"₹ {total_sales_value:,.2f}")
    with col2:
        st.metric("Total Items Sold", f"{int(total_items_sold)}")
    with col3:
        st.metric("Average Order Value", f"₹ {avg_order_value:,.2f}")

    st.divider()

    # Display Filtered Data
    st.subheader("Filtered Sales Records")
    st.dataframe(filtered_df, use_container_width=True)

    # Visualizations (Optional extras)
    if not filtered_df.empty:
        st.subheader("Sales Trends")
        chart_data = filtered_df.groupby('Date')['Total Sales'].sum().reset_index()
        st.line_chart(chart_data.set_index('Date'))

except Exception as e:
    st.error(f"Error loading file: {e}")
    st.info("Please ensure 'Big_Shop_Sales.csv' is in the same folder as this script.")

