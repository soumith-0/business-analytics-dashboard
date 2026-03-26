import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_sales_data(rows=5000):
    np.random.seed(42)  # For reproducibility

    # Date range for 2024
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 12, 31)
    date_range = [start_date + timedelta(days=x) for x in range((end_date - start_date).days + 1)]

    dates = np.random.choice(date_range, rows)
    regions = np.random.choice(['North', 'South', 'East', 'West', 'Central'], rows)
    categories = np.random.choice(['Electronics', 'Furniture', 'Office Supplies', 'Clothing'], rows)
    
    # Generate sub-categories
    sub_categories = []
    for cat in categories:
        if cat == 'Electronics':
            sub_categories.append(np.random.choice(['Phones', 'Laptops', 'Cameras', 'Accessories']))
        elif cat == 'Furniture':
            sub_categories.append(np.random.choice(['Chairs', 'Tables', 'Bookcases', 'Furnishings']))
        elif cat == 'Office Supplies':
            sub_categories.append(np.random.choice(['Paper', 'Binders', 'Art', 'Storage']))
        else: # Clothing
            sub_categories.append(np.random.choice(['Shirts', 'Pants', 'Shoes', 'Outerwear']))

    # Generate realistic revenue/profit margins per category
    revenue = []
    profit = []
    
    for cat in categories:
        if cat == 'Electronics':
            rev = np.random.uniform(200, 2000)
            prof = rev * np.random.uniform(0.1, 0.4)
        elif cat == 'Furniture':
            rev = np.random.uniform(100, 1500)
            prof = rev * np.random.uniform(0.05, 0.3)
        elif cat == 'Office Supplies':
            rev = np.random.uniform(10, 200)
            prof = rev * np.random.uniform(0.2, 0.6)
        else:
            rev = np.random.uniform(20, 300)
            prof = rev * np.random.uniform(0.15, 0.5)
            
        revenue.append(round(rev, 2))
        profit.append(round(prof, 2))

    df = pd.DataFrame({
        'Date': dates,
        'Region': regions,
        'Category': categories,
        'Sub-Category': sub_categories,
        'Revenue': revenue,
        'Profit': profit
    })
    
    # Sort by date
    df = df.sort_values(by='Date').reset_index(drop=True)
    
    # Save to CSV
    df.to_csv('sales_data.csv', index=False)
    print("Generated sales_data.csv with {} rows.".format(rows))

if __name__ == '__main__':
    generate_sales_data()
