from django.urls import path
from . import views
urlpatterns = [
    path('suppliers/', views.supplier_list, name='supplier_list'),
    path('purchase/new/', views.purchase_new, name='purchase_new'),
    path('purchase/create/', views.purchase_create, name='purchase_create'),
    path('purchases/', views.purchase_list, name='purchase_list'),
]