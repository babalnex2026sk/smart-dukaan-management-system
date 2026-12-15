from django.db import models
from accounts.models import Shop

class Expense(models.Model):
    CATEGORY_CHOICES = [
        ('rent', 'Kiraya'),
        ('electricity', 'Bijli'),
        ('salary', 'Vetan'),
        ('transport', 'Transport'),
        ('other', 'Aur Kharcha'),
    ]
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='expenses')
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    note = models.TextField(blank=True)
    date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} - ₹{self.amount}"