import csv
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db import transaction
from statements.models import Account, Statement, StatementItem

def statement_import(file_handler):
    with transaction.atomic():
        StatementItem.objects.all().delete()
        Statement.objects.all().delete()
        Account.objects.all().delete()

        reader = list(csv.DictReader(file_handler))

        accounts = {}
        for row in reader:
            name = row['account']
            currency = row['currency']

            if name in accounts and accounts[name].currency != currency:
                raise ValidationError(
                    f"Invalid currency for account {name}: expected {accounts[name].currency}, got {currency}"
                )

            if name not in accounts:
                accounts[name] = Account(name=name, currency=currency)

        Account.objects.bulk_create(accounts.values())
        accounts = {a.name: a for a in Account.objects.all()}

        statements = {}
        for row in reader:
            acc = accounts[row['account']]
            key = (acc.name, row['date'])
            if key not in statements:
                statements[key] = Statement(account=acc, date=row['date'])

        Statement.objects.bulk_create(statements.values())
        statements = {
            (s.account.name, str(s.date)): s
            for s in Statement.objects.all()
        }

        items = []
        for row in reader:
            acc_name = row['account']
            key = (acc_name, row['date'])
            st = statements[key]
            items.append(
                StatementItem(
                    statement=st,
                    amount=Decimal(row['amount']),
                    currency=row['currency'],
                    title=row['title'],
                    comments='',
                )
            )
        StatementItem.objects.bulk_create(items, batch_size=5000)

        for account in Account.objects.all():
            account.update_balance()

        return len(items)
