import csv
import random
from datetime import datetime, timedelta
from collections import Counter

# Set random seed for reproducibility
random.seed(42)

# Financial services products
products = [
    "Investment Advisory Service",
    "Retirement Planning Consultation",
    "Life Insurance Policy",
    "Health Insurance Plan",
    "Auto Insurance Policy",
    "Home Insurance Policy",
    "Mutual Fund Investment",
    "ETF Portfolio",
    "Stock Trading Account",
    "Cryptocurrency Trading Account",
    "Personal Loan",
    "Mortgage Loan",
    "Credit Card",
    "Savings Account",
    "Checking Account",
    "Certificate of Deposit (CD)",
    "Wealth Management Service",
    "Tax Preparation Service",
    "Estate Planning Consultation",
    "Business Insurance Policy"
]

# Base prices for each product (in USD)
base_prices = {
    "Investment Advisory Service": 500,
    "Retirement Planning Consultation": 300,
    "Life Insurance Policy": 150,
    "Health Insurance Plan": 200,
    "Auto Insurance Policy": 120,
    "Home Insurance Policy": 180,
    "Mutual Fund Investment": 1000,
    "ETF Portfolio": 2500,
    "Stock Trading Account": 50,
    "Cryptocurrency Trading Account": 75,
    "Personal Loan": 5000,
    "Mortgage Loan": 250000,
    "Credit Card": 0,
    "Savings Account": 0,
    "Checking Account": 0,
    "Certificate of Deposit (CD)": 10000,
    "Wealth Management Service": 2000,
    "Tax Preparation Service": 400,
    "Estate Planning Consultation": 600,
    "Business Insurance Policy": 350
}

# Generate date range: 12 months of data
start_date = datetime(2023, 1, 1)
end_date = datetime(2023, 12, 31)
date_range = []
current_date = start_date
while current_date <= end_date:
    date_range.append(current_date)
    current_date += timedelta(days=1)

# Generate synthetic sales data
sales_data = []

# Generate approximately 5500 transactions
num_transactions = 5500

for _ in range(num_transactions):
    # Random date within range
    date = random.choice(date_range)
    
    # Select product
    product = random.choice(products)
    
    # Generate quantity (most products are 1, but investments can be multiple)
    if "Investment" in product or "Portfolio" in product or "Fund" in product:
        quantity = random.choices([1, 2, 3, 4, 5], weights=[60, 20, 10, 5, 5])[0]
    elif "Loan" in product or "Mortgage" in product:
        quantity = 1
    elif "Account" in product:
        quantity = random.choices([1, 2], weights=[85, 15])[0]
    else:
        quantity = 1
    
    # Generate price with some variation
    base_price = base_prices[product]
    
    # Add seasonal variation and random fluctuations
    month = date.month
    
    # Higher sales in Q1 (tax season) and Q4 (year-end planning)
    if month in [1, 2, 3, 12]:
        price_multiplier = random.uniform(0.95, 1.10)
    elif month in [4, 5, 6]:
        price_multiplier = random.uniform(0.90, 1.05)
    else:
        price_multiplier = random.uniform(0.92, 1.08)
    
    # For loans, add more variation
    if "Loan" in product:
        price = base_price * random.uniform(0.8, 1.2)
    else:
        price = base_price * price_multiplier
    
    # Round to 2 decimal places
    price = round(price, 2)
    
    sales_data.append({
        'date': date.strftime('%Y-%m-%d'),
        'product': product,
        'quantity': quantity,
        'price': price
    })

# Sort by date
sales_data.sort(key=lambda x: x['date'])

# Save to CSV
with open('sales_data.csv', 'w', newline='') as csvfile:
    fieldnames = ['date', 'product', 'quantity', 'price']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    
    writer.writeheader()
    for row in sales_data:
        writer.writerow(row)

# Print summary statistics
print("Generated {} sales transactions".format(len(sales_data)))
print("Date range: {} to {}".format(sales_data[0]['date'], sales_data[-1]['date']))
print("\nProduct distribution:")
product_counts = Counter(row['product'] for row in sales_data)
for product, count in product_counts.most_common():
    print("  {}: {}".format(product, count))
total_revenue = sum(row['quantity'] * row['price'] for row in sales_data)
print("\nTotal revenue: ${:,.2f}".format(total_revenue))
print("\nFirst few rows:")
for i, row in enumerate(sales_data[:10]):
    print("  {}: {} - {} x ${:.2f} = ${:.2f}".format(
        row['date'], row['product'], row['quantity'], row['price'],
        row['quantity'] * row['price']))
