# Sales Analysis for Financial Services

A Python-based sales analysis tool designed for the financial services industry. This project processes transaction data, calculates key performance metrics, and generates insightful visualizations to support data-driven business decisions.

## What It Solves

This tool helps financial services companies:
- **Generate synthetic sales data** for testing and development purposes
- **Analyze sales performance** by identifying monthly trends, best-selling products, and revenue leaders
- **Visualize data** through comprehensive charts including monthly sales trends, top products by revenue, and revenue distribution
- **Gain insights** into which products drive revenue and identify sales patterns over time

## Features

- **Data Generation**: Creates realistic synthetic sales data with seasonal variations
- **Monthly Sales Analysis**: Calculates and displays total sales per month
- **Product Performance**: Identifies best-selling products by quantity and highest revenue products
- **Data Visualization**: Generates bar charts and pie charts for visual analysis
- **Dual Implementation**: Supports both pandas-based and standard library approaches

## Tools & Technologies

- **pandas** - Data manipulation and analysis
- **matplotlib** - Data visualization and charting
- **numpy** - Numerical operations for color schemes
- **Python Standard Library** - CSV handling, datetime, collections (with fallback support)

## Project Structure

```
sales_analysis/
├── generate_sales_data.py    # Script to generate synthetic sales data
├── parse.py                  # Main analysis and visualization script
├── sales_data.csv            # Generated sales data
├── sales_per_month.png       # Monthly sales bar chart
├── top5_products.png         # Top 5 products by revenue chart
└── revenue_pie_excluding_mortgage.png  # Revenue distribution pie chart
```

## Usage

1. **Generate Sales Data**:
   ```bash
   python3 generate_sales_data.py
   ```

2. **Run Analysis**:
   ```bash
   python3 parse.py
   ```

## Installation

```bash
pip install pandas matplotlib numpy
```

## Project Status

⚠️ **This is a starter project (prototype)** that demonstrates core sales analysis capabilities. I'm actively working on refining, enriching, and transforming this into a higher-value, more sophisticated solution.

### Future Enhancements

- Interactive dashboards
- Advanced statistical analysis
- Database integration
- Real-time data processing
- Machine learning for sales forecasting
- Web application interface
- API development for data access

Contributions, suggestions, and feedback are welcome as this project evolves into a more comprehensive solution

# Want to discuss it further? Drop me a mail at youssef.labbi28@gmail.com and we can set up a call or meet up.

---

**Note**: This project uses synthetic data for demonstration purposes. In production, it would integrate with real sales databases and systems.

