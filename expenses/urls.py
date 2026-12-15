from django.urls import path
from . import views
urlpatterns = [
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/add/', views.expense_add, name='expense_add'),
    path('expenses/delete/<int:pk>/', views.expense_delete, name='expense_delete'),
]