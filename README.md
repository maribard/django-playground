# Django Playground

## Requirements

- Python >= 3.11  
- Django >= 5  
- SQLite3  

## What it does

This project is a small Django application for managing accounts, statements, and statement items.  
It can import CSV data, calculate balances, and generate monthly turnover reports.

## How to use

1. Run the initial data import:
   ```
   python example_init.py

2. For large CSV files:
   ```
   python example_init.py tests/data/big_data.csv

3. Running tests:
   ```bach
    pytest tests/test_statements.py -v -s
