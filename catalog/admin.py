from django.contrib import admin
from .models import Product
# Register your models here.

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku', 'unit_price', 'stock_quantity', 'recorder_level', 'updated_at')
    search_fields = ("name", "sku")