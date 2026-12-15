from django.urls import path
from . import views
urlpatterns = [
    path('sale/new/', views.sale_new, name='sale_new'),
    path('sale/create/', views.sale_create, name='sale_create'),
    path('sales/', views.sale_list, name='sale_list'),
    path('sale/bill/<int:pk>/', views.sale_bill, name='sale_bill'),
]