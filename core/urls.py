from django.urls import path
from . import views
urlpatterns = [
    path('reports/', views.report_view, name='reports'),
]