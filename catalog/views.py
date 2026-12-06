from django.shortcuts import redirect,render
from django.contrib import messages
from django.db import IntegrityError
from .forms import ProductForm
from .models import Product

def product_list(request):
    products = Product.objects.order_by("name")
    low_stock_count = sum(1 for p in products if p.is_low_stock())
    return render(request, "catalog/product_list.html",
                  {
                      "products": products,
                      "low_stock_count": low_stock_count
                },
                )


def product_add(request):
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Product added to inventory.")
                return redirect("product_list")
            except IntegrityError:
                messages.error(request, "A product with that SKU already exists.")
    else:
        form = ProductForm()

    return render(request, "catalog/product_form.html", {"form": form})