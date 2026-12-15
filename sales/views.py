import json
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from accounts.models import Profile
from inventory.models import Product
from customers.models import Customer
from .models import Sale, SaleItem

def get_shop(request):
    return Profile.objects.get(user=request.user).shop

@login_required
def sale_new(request):
    shop = get_shop(request)
    products = Product.objects.filter(shop=shop, is_active=True, stock_qty__gt=0)
    customers = Customer.objects.filter(shop=shop, is_active=True)
    return render(request, 'sales/sale_new.html', {'products': products, 'customers': customers})

@login_required
def sale_create(request):
    if request.method != 'POST':
        return redirect('sale_new')
    shop = get_shop(request)
    data = json.loads(request.body)
    items = data.get('items', [])
    discount = Decimal(str(data.get('discount', 0)))
    payment_type = data.get('payment_type', 'cash')
    customer_id = data.get('customer_id')

    with transaction.atomic():
        total = sum(Decimal(str(i['qty'])) * Decimal(str(i['price'])) for i in items)
        final = total - discount
        customer = None
        if payment_type == 'udhaar' and customer_id:
            customer = get_object_or_404(Customer, id=customer_id, shop=shop)

        sale = Sale.objects.create(
            shop=shop, customer=customer,
            total_amount=total, discount=discount,
            final_amount=final, payment_type=payment_type
        )
        for i in items:
            product = get_object_or_404(Product, id=i['id'], shop=shop)
            qty = Decimal(str(i['qty']))
            # Stock Check
            if product.stock_qty < qty:
                raise Exception(f"{product.name} ka stock kam hai!")
            product.stock_qty -= qty
            product.save()
            SaleItem.objects.create(sale=sale, product=product, qty=qty, price=Decimal(str(i['price'])), total=qty*Decimal(str(i['price'])))

        if payment_type == 'udhaar' and customer:
            customer.opening_balance += final
            customer.save()

    return JsonResponse({'success': True, 'sale_id': sale.id})

@login_required
def sale_list(request):
    shop = get_shop(request)
    sales = Sale.objects.filter(shop=shop, is_cancelled=False).order_by('-created_at')[:50]
    today_total = sum([s.final_amount for s in Sale.objects.filter(shop=shop, created_at__date=__import__('datetime').date.today(), is_cancelled=False)])
    return render(request, 'sales/sale_list.html', {'sales': sales, 'today_total': today_total})

@login_required
def sale_bill(request, pk):
    shop = get_shop(request)
    sale = get_object_or_404(Sale, pk=pk, shop=shop)
    return render(request, 'sales/bill.html', {'sale': sale, 'shop': shop})