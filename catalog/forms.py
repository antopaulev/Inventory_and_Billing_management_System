from django import forms
from .models import Product

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "sku", "unit_price", "stock_quantity", "reorder_level"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g., Wireless Mouse"}),
            "sku": forms.TextInput(attrs={"placeholder": "e.g., WM-101"}),
            "unit_price": forms.NumberInput(attrs={"step": "0.01", "min": "0.01"}),
            "stock_quantity": forms.NumberInput(attrs={"min": "0"}),
            "reorder_level": forms.NumberInput(attrs={"min": "0"}),
        }