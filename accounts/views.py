from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.shortcuts import redirect
from .forms import SignupForm
from .models import Shop, Profile

def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            shop = Shop.objects.create(
                owner=user,
                name=form.cleaned_data['shop_name'],
                phone=form.cleaned_data['phone']
            )
            Profile.objects.create(user=user, shop=shop, role='owner')
            login(request, user)
            return redirect('dashboard')
    else:
        form = SignupForm()
    return render(request, 'accounts/signup.html', {'form': form})

@login_required
def dashboard_view(request):
    profile = Profile.objects.get(user=request.user)
    return render(request, 'accounts/dashboard.html', {'profile': profile})

def logout_view(request):
    logout(request)
    return redirect('login')


from inventory.models import Product
from customers.models import Customer

def reports_view(request):
    from inventory.models import Product
    from customers.models import Customer
    products = Product.objects.all()
    total_products = products.count()
    total_grahak = Customer.objects.count()
    total_stock = sum(p.stock_qty for p in products)
    stock_value = sum(p.stock_qty * p.selling_price for p in products)
    low_stock = products.filter(stock_qty__lt=5).count()
    return render(request, 'accounts/reports.html', {
        'total_products': total_products,
        'total_grahak': total_grahak,
        'total_stock': total_stock,
        'stock_value': stock_value,
        'today_sales': 0,
        'month_sales': 0,
        'month_purchases': 0,
        'month_expenses': 0,
        'month_profit': 0,
        'last_7_days': [],
        'top_products': [],
        'low_stock': low_stock,
        'total_udhaar': 0,
    })
