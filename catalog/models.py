from django.db import models

# Create your models here.
class Product(models.Model):
    name = models.CharField(max_length=150)
    sku = models.CharField(max_length = 50, unique=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = models.PositiveIntegerField(default = 0)
    recorder_level = models.PositiveIntegerField(default = 5)
    updated_at = models.DateTimeField(auto_now=True)

    def is_low_stock(self):
        return self.stock_quantity <= self.recorder_level
    
    def __str__(self):
        return f"{self.name} ({self.sku})"
