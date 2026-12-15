import json
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from accounts.models import Profile
from inventory.models import Product
from .models import Supplier, Purchase, PurchaseItem
from .forms import SupplierForm

def get_shop(request):
    return Profile.objects.get(user=request.user).shop

@login_required
def supplier_list(request):
    shop = get_shop(request)
    suppliers = Supplier.objects.filter(shop=shop, is_active=True)
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            s = form.save(commit=False); s.shop = shop; s.save()
            return redirect('supplier_list')
    else:
        form = SupplierForm()
    return render(request, 'purchases/supplier_list.html', {'suppliers': suppliers, 'form': form})

@login_required
def purchase_new(request):
    shop = get_shop(request)
    products = Product.objects.filter(shop=shop, is_active=True)
    suppliers = Supplier.objects.filter(shop=shop, is_active=True)
    return render(request, 'purchases/purchase_new.html', {'products': products, 'suppliers': suppliers})

@login_required
def purchase_create(request):
    if request.method != 'POST':
        return redirect('purchase_new')
    shop = get_shop(request)
    data = json.loads(request.body)
    items = data.get('items', [])
    paid = Decimal(str(data.get('paid_amount', 0)))
    supplier_id = data.get('supplier_id')
    supplier = get_object_or_404(Supplier, id=supplier_id, shop=shop) if supplier_id else None

    with transaction.atomic():
        total = sum(Decimal(str(i['qty'])) * Decimal(str(i['price'])) for i in items)
        purchase = Purchase.objects.create(shop=shop, supplier=supplier, total_amount=total, paid_amount=paid)
        for i in items:
            product = get_object_or_404(Product, id=i['id'], shop=shop)
            qty = Decimal(str(i['qty']))
            price = Decimal(str(i['price']))
            product.stock_qty += qty
            product.purchase_price = price
            product.save()
            PurchaseItem.objects.create(purchase=purchase, product=product, qty=qty, price=price, total=qty*price)
        if supplier:
            supplier.opening_balance += (total - paid)
            supplier.save()
    return JsonResponse({'success': True, 'purchase_id': purchase.id})

@login_required
def purchase_list(request):
    shop = get_shop(request)
    purchases = Purchase.objects.filter(shop=shop, is_cancelled=False).order_by('-created_at')[:50]
    return render(request, 'purchases/purchase_list.html', {'purchases': purchases})