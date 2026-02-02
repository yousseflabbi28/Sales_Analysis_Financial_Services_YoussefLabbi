import csv
from datetime import datetime
from collections import defaultdict, Counter

# Import matplotlib.pyplot for charting
try:
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    import numpy as np
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    plt = None
    mdates = None
    np = None
    print("Note: matplotlib not available. Charting functions will be disabled.")

# Try to import pandas for data loading
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    print("Note: pandas not available. Using standard library CSV reader.")
    pd = None  # Set to None if not available

def parse_sales_data(filename='sales_data.csv', use_pandas=None):
    """
    Parse the sales data CSV file and return a list of dictionaries.
    
    Args:
        filename: Path to the CSV file
        use_pandas: If True, use pandas. If False, use standard library. If None, auto-detect.
        
    Returns:
        List of dictionaries with parsed sales data
    """
    # Auto-detect pandas availability if not specified
    if use_pandas is None:
        use_pandas = PANDAS_AVAILABLE
    
    # Use pandas if available and requested
    if use_pandas and PANDAS_AVAILABLE:
        try:
            df = pd.read_csv(filename)
            # Convert date column to datetime
            df['date'] = pd.to_datetime(df['date'])
            # Calculate revenue
            df['revenue'] = df['quantity'] * df['price']
            # Convert to list of dictionaries
            sales_data = df.to_dict('records')
            return sales_data
        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")
            return None
        except Exception as e:
            print(f"Error parsing file with pandas: {e}")
            return None
    
    # Fallback to standard library CSV reader
    sales_data = []
    
    try:
        with open(filename, 'r') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                # Convert date string to datetime object
                row['date'] = datetime.strptime(row['date'], '%Y-%m-%d')
                # Convert quantity and price to appropriate types
                row['quantity'] = int(row['quantity'])
                row['price'] = float(row['price'])
                # Calculate total revenue for this transaction
                row['revenue'] = row['quantity'] * row['price']
                sales_data.append(row)
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return None
    except Exception as e:
        print(f"Error parsing file: {e}")
        return None
    
    return sales_data

def get_summary_stats(sales_data):
    """
    Calculate summary statistics from sales data.
    
    Args:
        sales_data: List of dictionaries with sales data
        
    Returns:
        Dictionary with summary statistics
    """
    if not sales_data:
        return None
    
    total_revenue = sum(row['revenue'] for row in sales_data)
    total_transactions = len(sales_data)
    total_quantity = sum(row['quantity'] for row in sales_data)
    
    # Date range
    dates = [row['date'] for row in sales_data]
    min_date = min(dates)
    max_date = max(dates)
    
    # Product statistics
    product_counts = Counter(row['product'] for row in sales_data)
    product_revenue = defaultdict(float)
    for row in sales_data:
        product_revenue[row['product']] += row['revenue']
    
    # Average transaction value
    avg_transaction = total_revenue / total_transactions if total_transactions > 0 else 0
    
    return {
        'total_revenue': total_revenue,
        'total_transactions': total_transactions,
        'total_quantity': total_quantity,
        'date_range': (min_date, max_date),
        'avg_transaction_value': avg_transaction,
        'product_counts': dict(product_counts),
        'product_revenue': dict(product_revenue)
    }

def filter_by_date_range(sales_data, start_date, end_date):
    """
    Filter sales data by date range.
    
    Args:
        sales_data: List of dictionaries with sales data
        start_date: Start date (datetime object or string 'YYYY-MM-DD')
        end_date: End date (datetime object or string 'YYYY-MM-DD')
        
    Returns:
        Filtered list of sales data
    """
    if isinstance(start_date, str):
        start_date = datetime.strptime(start_date, '%Y-%m-%d')
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, '%Y-%m-%d')
    
    return [row for row in sales_data 
            if start_date <= row['date'] <= end_date]

def filter_by_product(sales_data, products):
    """
    Filter sales data by product(s).
    
    Args:
        sales_data: List of dictionaries with sales data
        products: Single product name (string) or list of product names
        
    Returns:
        Filtered list of sales data
    """
    if isinstance(products, str):
        products = [products]
    
    return [row for row in sales_data if row['product'] in products]

def get_monthly_revenue(sales_data):
    """
    Calculate monthly revenue totals.
    
    Args:
        sales_data: List of dictionaries with sales data
        
    Returns:
        Dictionary with month-year as key and revenue as value
    """
    monthly_revenue = defaultdict(float)
    
    for row in sales_data:
        month_key = row['date'].strftime('%Y-%m')
        monthly_revenue[month_key] += row['revenue']
    
    return dict(monthly_revenue)

def get_best_selling_product(sales_data):
    """
    Determine the best-selling product by quantity sold.
    
    Args:
        sales_data: List of dictionaries with sales data
        
    Returns:
        Tuple of (product_name, total_quantity)
    """
    if not sales_data:
        return None, 0
    
    product_quantities = defaultdict(int)
    for row in sales_data:
        product_quantities[row['product']] += row['quantity']
    
    best_selling = max(product_quantities.items(), key=lambda x: x[1])
    return best_selling

def get_highest_revenue_product(sales_data):
    """
    Determine the product with the highest revenue.
    
    Args:
        sales_data: List of dictionaries with sales data
        
    Returns:
        Tuple of (product_name, total_revenue)
    """
    if not sales_data:
        return None, 0
    
    stats = get_summary_stats(sales_data)
    product_revenue = stats['product_revenue']
    
    highest_revenue = max(product_revenue.items(), key=lambda x: x[1])
    return highest_revenue

def chart_sales_by_month(sales_data, save_path='sales_by_month.png', df=None):
    """
    Create a chart showing sales by month.
    
    Args:
        sales_data: List of dictionaries with sales data
        save_path: Path to save the chart image
        df: Optional pandas DataFrame (if provided, uses pandas-based approach)
    """
    if not MATPLOTLIB_AVAILABLE:
        print("Error: matplotlib is not installed. Please install it with: pip install matplotlib")
        return False
    
    # Use pandas-based approach if DataFrame is provided and pandas is available
    if df is not None and PANDAS_AVAILABLE:
        try:
            # Calculate sales per month using pandas
            df['month'] = df['date'].dt.to_period('M')
            sales_per_month = df.groupby('month').apply(lambda d: (d['quantity'] * d['price']).sum())
            sales_per_month = sales_per_month.sort_index()
            
            # Convert index to string for plotting
            sales_per_month.index = sales_per_month.index.astype(str)
            
            # Create the plot
            plt.figure(figsize=(6, 4))
            ax = sales_per_month.plot(kind='bar')
            plt.title("Sales by Month")
            plt.xlabel("Month")
            plt.ylabel("Revenue (M $)")
            plt.xticks(rotation=45, ha='right')
            # Format y-axis to show in millions
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1e6:.1f}M'))
            plt.tight_layout()
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Chart saved to {save_path}")
            plt.close()
            return True
        except Exception as e:
            print(f"Error with pandas-based charting: {e}")
            print("Falling back to dictionary-based method...")
    
    # Fallback to dictionary-based method
    monthly_revenue = get_monthly_revenue(sales_data)
    
    # Sort months chronologically
    sorted_months = sorted(monthly_revenue.keys())
    months = [datetime.strptime(m, '%Y-%m') for m in sorted_months]
    revenues = [monthly_revenue[m] for m in sorted_months]
    
    # Create the plot
    plt.figure(figsize=(6, 4))
    ax = plt.gca()
    plt.bar(months, revenues)
    plt.title("Sales by Month")
    plt.xlabel("Month")
    plt.ylabel("Revenue (M $)")
    plt.xticks(rotation=45, ha='right')
    # Format y-axis to show in millions
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1e6:.1f}M'))
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Chart saved to {save_path}")
    plt.close()
    return True

def chart_top_5_products_by_revenue(sales_data, save_path='top_5_products.png', df=None):
    """
    Create a bar chart showing top 5 products by revenue.
    
    Args:
        sales_data: List of dictionaries with sales data
        save_path: Path to save the chart image
        df: Optional pandas DataFrame (if provided, uses pandas-based approach)
    """
    if not MATPLOTLIB_AVAILABLE:
        print("Error: matplotlib is not installed. Please install it with: pip install matplotlib")
        return False
    
    # Use pandas-based approach if DataFrame is provided and pandas is available
    if df is not None and PANDAS_AVAILABLE:
        try:
            # Calculate revenue per product
            sales_prod = df.groupby('product').apply(lambda d: (d['quantity'] * d['price']).sum()).reset_index()
            sales_prod.columns = ['product', 'revenue']
            sales_prod = sales_prod.set_index('product')
            
            # Get top 5 products
            top5 = sales_prod.nlargest(5, 'revenue')
            
            # Create the plot
            plt.figure(figsize=(6, 4))
            ax = plt.gca()
            plt.bar(top5.index, top5['revenue'], color='red')
            plt.title("Top 5 Products by Revenue")
            plt.ylabel("Revenue (M $)")
            plt.xlabel("Product")
            plt.xticks(rotation=45, ha='right')
            # Format y-axis to show in millions
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1e6:.1f}M'))
            plt.tight_layout()
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Chart saved to {save_path}")
            plt.close()
            return True
        except Exception as e:
            print(f"Error with pandas-based charting: {e}")
            print("Falling back to dictionary-based method...")
    
    # Fallback to dictionary-based method
    stats = get_summary_stats(sales_data)
    product_revenue = stats['product_revenue']
    
    # Get top 5 products
    sorted_products = sorted(product_revenue.items(), key=lambda x: x[1], reverse=True)
    top_5 = sorted_products[:5]
    
    products = [p[0] for p in top_5]
    revenues = [p[1] for p in top_5]
    
    # Create the plot
    plt.figure(figsize=(6, 4))
    ax = plt.gca()
    plt.bar(products, revenues, color='red')
    plt.title("Top 5 Products by Revenue")
    plt.ylabel("Revenue (M $)")
    plt.xlabel("Product")
    plt.xticks(rotation=45, ha='right')
    # Format y-axis to show in millions
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1e6:.1f}M'))
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Chart saved to {save_path}")
    plt.close()
    return True

def chart_revenue_pie_excluding_mortgage(sales_data, save_path='revenue_pie_excluding_mortgage.png', df=None):
    """
    Create a pie chart showing revenue distribution by product, excluding Mortgage Loan.
    
    Args:
        sales_data: List of dictionaries with sales data
        save_path: Path to save the chart image
        df: Optional pandas DataFrame (if provided, uses pandas-based approach)
    """
    if not MATPLOTLIB_AVAILABLE:
        print("Error: matplotlib is not installed. Please install it with: pip install matplotlib")
        return False
    
    # Use pandas-based approach if DataFrame is provided and pandas is available
    if df is not None and PANDAS_AVAILABLE:
        try:
            # Calculate revenue per product
            sales_prod = df.groupby('product').apply(lambda d: (d['quantity'] * d['price']).sum()).reset_index()
            sales_prod.columns = ['product', 'revenue']
            
            # Exclude Mortgage Loan
            sales_prod = sales_prod[sales_prod['product'] != 'Mortgage Loan']
            
            # Calculate percentages
            total_revenue = sales_prod['revenue'].sum()
            sales_prod['percentage'] = (sales_prod['revenue'] / total_revenue * 100).round(2)
            
            # Create labels with product name and percentage
            labels = [f"{row['product']}\n{row['percentage']:.1f}%" 
                     for _, row in sales_prod.iterrows()]
            
            # Create the pie chart with yellow color scheme
            plt.figure(figsize=(10, 8))
            # Use yellow color scheme (various shades of yellow/gold)
            # Create yellow colors from light yellow to darker yellow/gold
            n = len(sales_prod)
            colors = [(1.0, 1.0, 0.2 + i*0.6/n) for i in range(n)]  # Yellow shades (RGB)
            plt.pie(sales_prod['revenue'], labels=labels, autopct='', 
                   colors=colors, startangle=90)
            plt.title("Revenue Distribution by Product\n(Excluding Mortgage Loan)", 
                     fontsize=14, fontweight='bold', pad=20)
            plt.tight_layout()
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Chart saved to {save_path}")
            plt.close()
            return True
        except Exception as e:
            print(f"Error with pandas-based charting: {e}")
            print("Falling back to dictionary-based method...")
    
    # Fallback to dictionary-based method
    stats = get_summary_stats(sales_data)
    product_revenue = stats['product_revenue']
    
    # Exclude Mortgage Loan
    product_revenue_filtered = {k: v for k, v in product_revenue.items() 
                               if k != 'Mortgage Loan'}
    
    # Calculate percentages
    total_revenue = sum(product_revenue_filtered.values())
    products = []
    revenues = []
    percentages = []
    labels = []
    
    for product, revenue in sorted(product_revenue_filtered.items(), 
                                  key=lambda x: x[1], reverse=True):
        products.append(product)
        revenues.append(revenue)
        pct = (revenue / total_revenue * 100)
        percentages.append(pct)
        labels.append(f"{product}\n{pct:.1f}%")
    
    # Create the pie chart with yellow color scheme
    plt.figure(figsize=(10, 8))
    # Use yellow color scheme (various shades of yellow/gold)
    # Create yellow colors from light yellow to darker yellow/gold
    n = len(products)
    colors = [(1.0, 1.0, 0.2 + i*0.6/n) for i in range(n)]  # Yellow shades (RGB)
    plt.pie(revenues, labels=labels, autopct='', 
           colors=colors, startangle=90)
    plt.title("Revenue Distribution by Product\n(Excluding Mortgage Loan)", 
             fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Chart saved to {save_path}")
    plt.close()
    return True

def print_summary(sales_data):
    """
    Print a formatted summary of the sales data.
    
    Args:
        sales_data: List of dictionaries with sales data
    """
    if not sales_data:
        print("No sales data available.")
        return
    
    stats = get_summary_stats(sales_data)
    
    print("=" * 60)
    print("SALES DATA SUMMARY")
    print("=" * 60)
    print(f"Total Transactions: {stats['total_transactions']:,}")
    print(f"Total Revenue: ${stats['total_revenue']:,.2f}")
    print(f"Total Quantity Sold: {stats['total_quantity']:,}")
    print(f"Average Transaction Value: ${stats['avg_transaction_value']:,.2f}")
    print(f"\nDate Range: {stats['date_range'][0].strftime('%Y-%m-%d')} to {stats['date_range'][1].strftime('%Y-%m-%d')}")
    
    print("\n" + "-" * 60)
    print("TOP 10 PRODUCTS BY REVENUE")
    print("-" * 60)
    sorted_products = sorted(stats['product_revenue'].items(), 
                            key=lambda x: x[1], reverse=True)
    for i, (product, revenue) in enumerate(sorted_products[:10], 1):
        print(f"{i:2d}. {product:40s} ${revenue:>12,.2f}")
    
    print("\n" + "-" * 60)
    print("MONTHLY REVENUE")
    print("-" * 60)
    monthly = get_monthly_revenue(sales_data)
    for month in sorted(monthly.keys()):
        print(f"{month}: ${monthly[month]:>12,.2f}")

if __name__ == '__main__':
    # Step 1: Load CSV data
    print("=" * 60)
    print("STEP 1: LOADING CSV DATA")
    print("=" * 60)
    
    df = None  # Initialize df variable
    
    # Use pandas if available
    if PANDAS_AVAILABLE:
        print("Loading data with pandas...")
        try:
            # Try sales_data.csv first (our generated file), then sales.csv
            import os
            if os.path.exists('sales_data.csv'):
                df = pd.read_csv('sales_data.csv')
            elif os.path.exists('sales.csv'):
                df = pd.read_csv('sales.csv')
            else:
                print("Error: Neither 'sales_data.csv' nor 'sales.csv' found.")
                exit(1)
            
            # Convert date column to datetime
            df['date'] = pd.to_datetime(df['date'])
            # Calculate revenue
            df['revenue'] = df['quantity'] * df['price']
            
            # Pandas-based monthly sales calculation
            df['month'] = df['date'].dt.to_period('M')
            sales_by_month = df.groupby('month').apply(lambda d: (d['quantity'] * d['price']).sum())
            sales_by_month = sales_by_month.sort_index()
            
            # Convert to list of dictionaries for compatibility with existing functions
            data = df.to_dict('records')
            print(f"✓ Successfully loaded {len(data):,} transactions using pandas\n")
        except Exception as e:
            print(f"Error loading with pandas: {e}")
            print("Falling back to standard library...")
            data = parse_sales_data('sales_data.csv', use_pandas=False)
            df = None  # Reset df if fallback
            if not data:
                print("Failed to load data. Exiting.")
                exit(1)
            print(f"✓ Successfully loaded {len(data):,} transactions\n")
    else:
        print("Parsing sales data (pandas not available)...")
        data = parse_sales_data('sales_data.csv', use_pandas=False)
        
        if not data:
            print("Failed to load data. Exiting.")
            exit(1)
        
        print(f"✓ Successfully loaded {len(data):,} transactions\n")
    
    # Step 2: Calculate total sales per month
    print("=" * 60)
    print("STEP 2: CALCULATING TOTAL SALES PER MONTH")
    print("=" * 60)
    
    # Dictionary-based method (works with or without pandas)
    monthly_revenue = get_monthly_revenue(data)
    print("Monthly Revenue Breakdown (Dictionary-based):")
    for month in sorted(monthly_revenue.keys()):
        print(f"  {month}: ${monthly_revenue[month]:>15,.2f}")
    total_monthly = sum(monthly_revenue.values())
    print(f"\n  Total: ${total_monthly:>15,.2f}\n")
    
    # Pandas-based method (if pandas is available and df exists)
    if PANDAS_AVAILABLE and df is not None:
        print("Monthly Revenue Breakdown (Pandas-based):")
        # Recalculate to ensure we have the latest data
        df['month'] = df['date'].dt.to_period('M')
        sales_by_month = df.groupby('month').apply(lambda d: (d['quantity'] * d['price']).sum())
        sales_by_month = sales_by_month.sort_index()
        print("Sales per month:")
        for month, revenue in sales_by_month.items():
            print(f"  {month}: ${revenue:>15,.2f}")
        print(f"\n  Total: ${sales_by_month.sum():>15,.2f}\n")
    
    # Step 3: Determine best-selling and highest revenue product
    print("=" * 60)
    print("STEP 3: BEST-SELLING AND HIGHEST REVENUE PRODUCTS")
    print("=" * 60)
    best_selling_product, best_selling_qty = get_best_selling_product(data)
    highest_revenue_product, highest_revenue = get_highest_revenue_product(data)
    
    # Dictionary-based method (works with or without pandas)
    print("Best-selling in total quantity:")
    print(f"  Product: {best_selling_product}")
    print(f"  Total Quantity Sold: {best_selling_qty:,} units")
    
    print(f"\nProduct with Higher revenue (quantity * price):")
    print(f"  Product: {highest_revenue_product}")
    print(f"  Total Revenue: ${highest_revenue:,.2f}")
    print(f"  (Calculated as: sum of quantity × price for all transactions)\n")
    
    # Pandas-based method (if pandas is available and df exists)
    if PANDAS_AVAILABLE and df is not None:
        print("Pandas-based calculations:")
        # Best-selling by total quantity
        product_quantities = df.groupby('product')['quantity'].sum()
        best_selling_pd = product_quantities.idxmax()
        best_qty_pd = product_quantities.max()
        print(f"  Best-selling in total quantity: {best_selling_pd} ({best_qty_pd:,} units)")
        
        # Highest revenue product
        product_revenue_pd = df.groupby('product').apply(lambda d: (d['quantity'] * d['price']).sum())
        highest_revenue_pd = product_revenue_pd.idxmax()
        highest_rev_pd = product_revenue_pd.max()
        print(f"  Product with Higher revenue: {highest_revenue_pd} (${highest_rev_pd:,.2f})\n")
    
    # Step 4: Charting sales by month
    print("=" * 60)
    print("STEP 4: CHARTING SALES BY MONTH")
    print("=" * 60)
    try:
        # Pass df if available for pandas-based charting
        chart_sales_by_month(data, 'sales_per_month.png', df=df if PANDAS_AVAILABLE and df is not None else None)
        print("✓ Sales by month chart created successfully\n")
    except Exception as e:
        print(f"✗ Error creating chart: {e}\n")
    
    # Step 5: Graph top 5 products by revenue
    print("=" * 60)
    print("STEP 5: GRAPHING TOP 5 PRODUCTS BY REVENUE")
    print("=" * 60)
    try:
        # Pass df if available for pandas-based charting
        chart_top_5_products_by_revenue(data, 'top5_products.png', df=df if PANDAS_AVAILABLE and df is not None else None)
        print("✓ Top 5 products chart created successfully\n")
    except Exception as e:
        print(f"✗ Error creating chart: {e}\n")
    
    # Step 6: Pie chart excluding Mortgage Loan
    print("=" * 60)
    print("STEP 6: REVENUE DISTRIBUTION PIE CHART (EXCLUDING MORTGAGE LOAN)")
    print("=" * 60)
    try:
        # Pass df if available for pandas-based charting
        chart_revenue_pie_excluding_mortgage(data, 'revenue_pie_excluding_mortgage.png', 
                                            df=df if PANDAS_AVAILABLE and df is not None else None)
        print("✓ Revenue pie chart created successfully\n")
    except Exception as e:
        print(f"✗ Error creating chart: {e}\n")
    
    # Additional summary
    print("=" * 60)
    print("ADDITIONAL SUMMARY")
    print("=" * 60)
    print_summary(data)
