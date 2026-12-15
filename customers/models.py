from django.db import models
from accounts.models import Shop

class Customer(models.Model):
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='customers')
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    opening_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text='Pehle ka bakaaya udhaar, agar ho to')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def total_udhaar(self):
        # Abhi ke liye opening balance hi udhaar hai, Phase 5 me sale se jud jayega
        return self.opening_balance