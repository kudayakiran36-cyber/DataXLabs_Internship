# Task 2: Superstore visual report

## Files

- `Sample-Superstore.csv` - the public sales dataset used for the report.
- `create_report.py` - the Python code that calculates the summaries and creates the charts.
- `../pdf/Task_2_Superstore_Visual_Report.pdf` - the two-page visual report.

## What the report shows

- The dataset has 9,994 order lines and no exact duplicate rows.
- Total sales are about $2.30 million and total profit is about $286,400.
- From 2015 to 2018, sales rose 51% and profit rose 89%.
- Furniture has a much lower profit margin than Technology and Office Supplies.
- Tables have a negative total profit, and the Central region has the lowest regional margin.

These are patterns in the dataset. They do not prove what caused the differences.

## Run it again

Install the two Python packages if needed:

```text
pip install pandas matplotlib
```

Then run the script:

```text
python create_report.py
```

It reads the CSV beside the script and recreates the report PDF in the sibling `pdf` folder.

## Data source

Sample Superstore CSV public mirror:
https://raw.githubusercontent.com/mikemooreviz/superstore/master/superstore.csv

The report uses totals for sales and profit. Profit margin is calculated as total profit divided by total sales.
