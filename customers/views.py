from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from accounts.models import Profile
from .models import Customer
from .forms import CustomerForm

def get_shop(request):
    return Profile.objects.get(user=request.user).shop

@login_required
def customer_list(request):
    shop = get_shop(request)
    search = request.GET.get('q', '')
    customers = Customer.objects.filter(shop=shop, is_active=True)
    if search:
        customers = customers.filter(name__icontains=search) | customers.filter(phone__icontains=search)
    total_udhaar = sum([c.total_udhaar for c in customers])
    return render(request, 'customers/customer_list.html', {'customers': customers, 'search': search, 'total_udhaar': total_udhaar})

@login_required
def customer_add(request):
    shop = get_shop(request)
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.shop = shop
            c.save()
            return redirect('customer_list')
    else:
        form = CustomerForm()
    return render(request, 'customers/customer_form.html', {'form': form, 'title': 'Naya Grahak Jodo'})

@login_required
def customer_edit(request, pk):
    shop = get_shop(request)
    customer = get_object_or_404(Customer, pk=pk, shop=shop)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            return redirect('customer_list')
    else:
        form = CustomerForm(instance=customer)
    return render(request, 'customers/customer_form.html', {'form': form, 'title': 'Grahak Edit Karo'})

@login_required
def customer_delete(request, pk):
    shop = get_shop(request)
    customer = get_object_or_404(Customer, pk=pk, shop=shop)
    customer.is_active = False
    customer.save()
    return redirect('customer_list')