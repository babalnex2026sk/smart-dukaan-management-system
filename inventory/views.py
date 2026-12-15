from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from accounts.models import Profile
from .models import Category, Product
from .forms import CategoryForm, ProductForm

def get_shop(request):
    return Profile.objects.get(user=request.user).shop

@login_required
def product_list(request):
    shop = get_shop(request)
    products = Product.objects.filter(shop=shop, is_active=True)
    low_count = products.filter(stock_qty__lte=5).count()
    search = request.GET.get('q', '')
    if search:
        products = products.filter(name__icontains=search)
    return render(request, 'inventory/product_list.html', {'products': products, 'low_count': low_count, 'search': search})

@login_required
def product_add(request):
    shop = get_shop(request)
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            p = form.save(commit=False)
            p.shop = shop
            p.save()
            return redirect('product_list')
    else:
        form = ProductForm()
        form.fields['category'].queryset = Category.objects.filter(shop=shop)
    return render(request, 'inventory/product_form.html', {'form': form, 'title': 'Naya Samaan Jodo'})

@login_required
def product_edit(request, pk):
    shop = get_shop(request)
    product = get_object_or_404(Product, pk=pk, shop=shop)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
        form.fields['category'].queryset = Category.objects.filter(shop=shop)
    return render(request, 'inventory/product_form.html', {'form': form, 'title': 'Samaan Edit Karo'})

@login_required
def product_delete(request, pk):
    shop = get_shop(request)
    product = get_object_or_404(Product, pk=pk, shop=shop)
    product.is_active = False
    product.save()
    return redirect('product_list')

@login_required
def category_list(request):
    shop = get_shop(request)
    cats = Category.objects.filter(shop=shop, is_active=True)
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.shop = shop
            c.save()
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'inventory/category_list.html', {'cats': cats, 'form': form})