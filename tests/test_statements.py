import os
import django
import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")
django.setup()

from statements.models import Account, Statement, StatementItem
from statements.reports import report_turnover_by_year_month
from example_init import main

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def get_csv_path(filename):
    return os.path.join(DATA_DIR, filename)


@pytest.fixture(scope="function")
def load_csv():
    def load(filename):
        csv_file = get_csv_path(filename)
        main(csv_file)
    return load


@pytest.mark.django_db
@pytest.mark.parametrize("filename,expected_accounts,expected_statements,expected_items", [
    ("example_data.csv", 2, 4, 9),
    ("small_data.csv", 3, 6, 6),
    ("empty_data.csv", 0, 0, 0),
])
def test_import_various_datasets(load_csv, filename, expected_accounts, expected_statements, expected_items):
    load_csv(filename)
    assert Account.objects.count() == expected_accounts
    assert Statement.objects.count() == expected_statements
    assert StatementItem.objects.count() == expected_items


@pytest.mark.django_db
@pytest.mark.parametrize("filename", ["example_data.csv"])
def test_account_balances(load_csv, filename):
    load_csv(filename)

    daily = Account.objects.get(name="DAILY")
    savings = Account.objects.get(name="SAVINGS")

    daily_items = StatementItem.objects.filter(statement__account=daily)
    total_daily = sum(item.amount for item in daily_items)
    assert daily.balance == total_daily

    savings_items = StatementItem.objects.filter(statement__account=savings)
    total_savings = sum(item.amount for item in savings_items)
    assert savings.balance == total_savings


@pytest.mark.django_db
@pytest.mark.parametrize("filename", ["example_data.csv"])
def test_report(load_csv, filename):
    load_csv(filename)

    report = report_turnover_by_year_month("2009-11-01", "2009-12-31")

    assert set(report.keys()) == {"2009-11", "2009-12"}

    incomes_nov = report["2009-11"]["incomes"]
    expenses_nov = report["2009-11"]["expenses"]

    assert incomes_nov["PLN"] == 8300.00
    assert expenses_nov["PLN"] == 3443.23

    incomes_dec = report["2009-12"]["incomes"]
    expenses_dec = report["2009-12"]["expenses"]

    assert incomes_dec["PLN"] == 20300.00
    assert expenses_dec["PLN"] == 114.59


@pytest.mark.django_db
@pytest.mark.parametrize("filename", ["example_data.csv"])
def test_print_account_balances(load_csv, filename):
    load_csv(filename)
    for acc in Account.objects.all():
        assert str(acc) == f'{acc.name} [{acc.currency}] -> {acc.balance}'


@pytest.mark.django_db
@pytest.mark.parametrize("filename", ["example_data.csv"])
def test_statement_items_have_valid_relations(load_csv, filename):
    load_csv(filename)
    for item in StatementItem.objects.all():
        assert item.statement is not None
        assert item.statement.account is not None


@pytest.mark.django_db
@pytest.mark.parametrize("filename", ["example_data.csv"])
def test_currency_consistency(load_csv, filename):
    load_csv(filename)
    for item in StatementItem.objects.all():
        assert item.currency == item.statement.account.currency


@pytest.mark.django_db
@pytest.mark.parametrize("filename", ["example_data.csv"])
def test_report_data_not_exist(load_csv, filename):
    load_csv(filename)
    report = report_turnover_by_year_month("2009-09-01", "2009-10-31")

    assert report == {}


@pytest.mark.django_db
@pytest.mark.parametrize("filename", ["small_data.csv"])
def test_report_two_currency(load_csv, filename):
    load_csv(filename)
    report = report_turnover_by_year_month("2025-09-01", "2025-09-30")

    assert set(report.keys()) == {"2025-09"}

    incomes_sep = report["2025-09"]["incomes"]
    expenses_sep = report["2025-09"]["expenses"]

    assert incomes_sep["PLN"] == 300.0
    assert incomes_sep["EUR"] == 500.0
    assert expenses_sep["PLN"] == 50.0


@pytest.mark.parametrize("filename", ["empty_data.csv"])
def test_report_empty_data(load_csv, filename):
    load_csv(filename)
    report = report_turnover_by_year_month("2009-09-01", "2009-10-31")

    assert report == {}


@pytest.mark.parametrize("filename", ["error_data.csv"])
def test_import_atomicity(filename):
    assert Account.objects.count() == 0
    assert Statement.objects.count() == 0
    assert StatementItem.objects.count() == 0

    error_csv = get_csv_path(filename)

    with pytest.raises(ValidationError) as exc_info:
        main(error_csv)

    assert "Invalid currency for account" in str(exc_info.value)

    assert Account.objects.count() == 0
    assert Statement.objects.count() == 0
    assert StatementItem.objects.count() == 0


@pytest.mark.django_db
def test_unique_account_date_constraint():
    acc = Account.objects.create(name="DAILY", currency="PLN")

    date_val = "2025-10-11"
    Statement.objects.create(account=acc, date=date_val)

    with pytest.raises(IntegrityError) as exc_info:
        Statement.objects.create(account=acc, date=date_val)

    assert "account_id" in str(exc_info.value)
    assert "date" in str(exc_info.value)
