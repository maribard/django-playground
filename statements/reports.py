from django.db.models import Sum, Case, When, F
from django.db.models.functions import TruncMonth
from collections import defaultdict
from statements.models import StatementItem


def report_turnover_by_year_month(period_begin, period_end):
    qs = (
        StatementItem.objects
        .filter(statement__date__range=(period_begin, period_end))
        .exclude(title__icontains="internal transfer")
        .annotate(year_month=TruncMonth('statement__date'))
        .values('year_month', 'currency')
        .annotate(
            incomes=Sum(Case(When(amount__gt=0, then=F('amount')))),
            expenses=Sum(Case(When(amount__lt=0, then=F('amount')))),
        )
        .order_by('year_month', 'currency')
    )

    result = defaultdict(lambda: {"incomes": {}, "expenses": {}})
    for row in qs:
        ym = row['year_month'].strftime("%Y-%m")
        curr = row['currency']
        if row['incomes']:
            result[ym]['incomes'][curr] = float(row['incomes'])
        if row['expenses']:
            result[ym]['expenses'][curr] = abs(float(row['expenses']))
    return dict(result)