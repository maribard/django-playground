from django.db import models
from django.db.models import Sum


class Account(models.Model):
    name = models.CharField(max_length=100)
    currency = models.CharField(max_length=3)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def update_balance(self):
        """Update balance based on all related StatementItems."""
        total = (
                self.statements
                .aggregate(total=Sum('statementitem__amount'))
                ['total'] or 0
        )
        self.balance = total
        self.save(update_fields=['balance'])
     
    def __str__(self):
        return f'{self.name} [{self.currency}] -> {self.balance}'


class Statement(models.Model):
    account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name='statements')
    date = models.DateField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['account', 'date'], name='unique_account_date')
        ]

    def __str__(self):
        return f'{self.account} → {self.date}'
    

class StatementItem(models.Model):
    statement = models.ForeignKey(Statement, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3)
    title = models.CharField(max_length=100)
    comments = models.TextField(blank=True, default='')

    def __str__(self):
        return f'[{self.statement}] {self.amount} {self.currency} → {self.title}, {self.comments}'
