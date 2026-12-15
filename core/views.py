from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F
from django.utils import timezone
from datetime import timedelta
from accounts.models import Profile
from sales.models import Sale, SaleItem
from purchases.models import Purchase
from expenses.models import Expense
from inventory.models import Product
from customers.models import Customer

@login_required
def report_view(request):
    shop = Profile.objects.get(user=request.user).shop
    today = timezone.now().date()
    month_start = today.replace(day=1)

    # Tumhara purana hisaab - Stock wala
    total_products = Product.objects.filter(shop=shop, is_active=True).count()
    total_grahak = Customer.objects.filter(shop=shop, is_active=True).count()
    total_stock = Product.objects.filter(shop=shop, is_active=True).aggregate(Sum('stock_qty'))['stock_qty__sum'] or 0
    stock_value = Product.objects.filter(shop=shop, is_active=True).aggregate(
        total=Sum(F('stock_qty') * F('selling_price'))
    )['total'] or 0

    # Naya hisaab - Bikri wala
    today_sales = Sale.objects.filter(shop=shop, created_at__date=today, is_cancelled=False).aggregate(Sum('final_amount'))['final_amount__sum'] or 0
    month_sales = Sale.objects.filter(shop=shop, created_at__date__gte=month_start, is_cancelled=False).aggregate(Sum('final_amount'))['final_amount__sum'] or 0
    month_purchases = Purchase.objects.filter(shop=shop, created_at__date__gte=month_start, is_cancelled=False).aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    month_expenses = Expense.objects.filter(shop=shop, date__gte=month_start, is_active=True).aggregate(Sum('amount'))['amount__sum'] or 0
    month_profit = month_sales - month_purchases - month_expenses

    total_udhaar = sum([c.opening_balance for c in Customer.objects.filter(shop=shop, is_active=True)])
    low_stock = Product.objects.filter(shop=shop, is_active=True, stock_qty__lte=5).count()

    # Pichhle 7 din graph
    last_7_days = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        amt = Sale.objects.filter(shop=shop, created_at__date=d, is_cancelled=False).aggregate(Sum('final_amount'))['final_amount__sum'] or 0
        last_7_days.append({'date': d.strftime('%d %b'), 'amount': float(amt)})

    top_products = SaleItem.objects.filter(sale__shop=shop, sale__is_cancelled=False).values('product__name').annotate(total_qty=Sum('qty'), total_amt=Sum('total')).order_by('-total_qty')[:5]

    return render(request, 'core/report.html', {
        'total_products': total_products,
        'total_grahak': total_grahak,
        'total_stock': total_stock,
        'stock_value': stock_value,
        'today_sales': today_sales,
        'month_sales': month_sales,
        'month_purchases': month_purchases,
        'month_expenses': month_expenses,
        'month_profit': month_profit,
        'total_udhaar': total_udhaar,
        'low_stock': low_stock,
        'last_7_days': last_7_days,
        'top_products': top_products,
    })