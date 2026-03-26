import pandas as pd

def load_data(file_path='sales_data.csv'):
    """Loads sales data from CSV and performs initial cleaning/typing."""
    df = pd.read_csv(file_path)
    df['Date'] = pd.to_datetime(df['Date'])
    df['Year'] = df['Date'].dt.year
    df['Month'] = df['Date'].dt.month
    df['Month_Name'] = df['Date'].dt.strftime('%b')
    return df

def get_kpis(df):
    """Calculates top-level Key Performance Indicators."""
    total_revenue = df['Revenue'].sum()
    total_profit = df['Profit'].sum()
    total_orders = len(df)
    profit_margin = (total_profit / total_revenue) * 100 if total_revenue > 0 else 0
    return total_revenue, total_profit, total_orders, profit_margin

def get_revenue_by_month(df):
    """Aggregates revenue by month."""
    monthly_sales = df.groupby(['Month', 'Month_Name'])['Revenue'].sum().reset_index()
    monthly_sales = monthly_sales.sort_values('Month')
    return monthly_sales

def get_sales_by_category(df):
    """Aggregates sales by main category."""
    category_sales = df.groupby('Category')['Revenue'].sum().reset_index()
    return category_sales

def get_sales_by_region(df):
    """Aggregates sales by region."""
    region_sales = df.groupby('Region')['Revenue'].sum().reset_index()
    return region_sales
