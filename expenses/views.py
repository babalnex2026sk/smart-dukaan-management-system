from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from accounts.models import Profile
from .models import Expense
from .forms import ExpenseForm
import datetime

def get_shop(request):
    return Profile.objects.get(user=request.user).shop

@login_required
def expense_list(request):
    shop = get_shop(request)
    month = request.GET.get('month', str(datetime.date.today().month))
    expenses = Expense.objects.filter(shop=shop, is_active=True, date__month=month).order_by('-date')
    total = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    return render(request, 'expenses/expense_list.html', {'expenses': expenses, 'total': total, 'month': month})

@login_required
def expense_add(request):
    shop = get_shop(request)
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            e = form.save(commit=False); e.shop = shop; e.save()
            return redirect('expense_list')
    else:
        form = ExpenseForm()
    return render(request, 'expenses/expense_form.html', {'form': form, 'title': 'Naya Kharcha Jodo'})

@login_required
def expense_delete(request, pk):
    shop = get_shop(request)
    e = get_object_or_404(Expense, pk=pk, shop=shop)
    e.is_active = False; e.save()
    return redirect('expense_list')