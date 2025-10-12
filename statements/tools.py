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

        accounts = {}
        statements = {}
        items = []

        for row in csv.DictReader(file_handler):
            acc_name = row['account']
            currency = row['currency']
            date = row['date']

            if acc_name in accounts:
                if accounts[acc_name].currency != currency:
                    raise ValidationError(
                        f"Invalid currency for account {acc_name}: "
                        f"expected {accounts[acc_name].currency}, got {currency}"
                    )
            else:
                acc = Account(name=acc_name, currency=currency)
                accounts[acc_name] = acc

            stmt_key = (acc_name, date)
            if stmt_key not in statements:
                st = Statement(account=accounts[acc_name], date=date)
                statements[stmt_key] = st

            st = statements[stmt_key]
            items.append(
                StatementItem(
                    statement=st,
                    amount=Decimal(row['amount']),
                    currency=currency,
                    title=row['title'],
                    comments='',
                )
            )

        Account.objects.bulk_create(accounts.values())
        accounts = {a.name: a for a in Account.objects.all()}

        for st_key, st in statements.items():
            st.account = accounts[st.account.name]
        Statement.objects.bulk_create(statements.values())
        statements = {
            (s.account.name, str(s.date)): s
            for s in Statement.objects.all()
        }

        for item in items:
            key = (item.statement.account.name, str(item.statement.date))
            item.statement = statements[key]
        StatementItem.objects.bulk_create(items, batch_size=5000)

        for account in Account.objects.all():
            account.update_balance()

        return len(items)
