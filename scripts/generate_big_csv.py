import csv
import os
import random
from datetime import datetime, timedelta


BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "tests", "data")
os.makedirs(DATA_DIR, exist_ok=True)

def generate_big_csv(filename="big_data.csv", n=1_000_000):
    accounts = ["BUSINESS", "DAILY", "BUSINESS_2", "SAVINGS"]
    currencies = ["PLN"]
    titles = ["Salary", "Groceries", "Bonus", "Freelance", "Equipment", "Travel", "Rent", "Coffee", "Transfer"]

    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 11, 8)
    delta_days = (end_date - start_date).days

    filepath = os.path.join(DATA_DIR, filename)

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["account", "date", "amount", "currency", "title"])

        for i in range(n):
            acc = random.choice(accounts)
            date = start_date + timedelta(days=random.randint(0, delta_days))
            currency = random.choice(currencies)
            title = random.choice(titles)

            amount = round(random.uniform(1, 10000), 2)
            if random.random() < 0.4:
                amount *= -1

            writer.writerow([acc, date.strftime("%Y-%m-%d"), amount, currency, title])

    print(f"Generated file '{filename}' with {n:,} records.")


if __name__ == "__main__":
    generate_big_csv("big_data.csv", n=1_000_000)
