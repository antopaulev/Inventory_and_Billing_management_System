from collections import defaultdict
from decimal import Decimal
import uuid
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from catalog.models import Product
from .models import Invoice, InvoiceItem


def invoice_list(request):
    invoices = Invoice.objects.order_by("-created_at")
    return render(request, "billing/invoice_list.html", {"invoices": invoices})


def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice.objects.prefetch_related("items__product"), pk=pk)
    return render(request, "billing/invoice_detail.html", {"invoice": invoice})


def invoice_create(request):
    products = Product.objects.order_by("name")

    if request.method == "POST":
        customer_name = request.POST.get("customer_name", "").strip()
        product_ids = request.POST.getlist("product_id")
        quantities = request.POST.getlist("quantity")

        if not customer_name:
            messages.error(request, "Please enter a customer name.")
            return render(request, "billing/invoice_form.html", {"products": products})

        # Combine duplicate product rows so stock checks happen cleanly per product
        requested_by_product = defaultdict(int)
        for pid, qty in zip(product_ids, quantities):
            if not pid or not qty:
                continue
            try:
                qty_int = int(qty)
                pid_int = int(pid)
            except ValueError:
                messages.error(request, "Invalid product or quantity.")
                return render(request, "billing/invoice_form.html", {"products": products})

            if qty_int <= 0:
                messages.error(request, "Quantity must be greater than zero.")
                return render(request, "billing/invoice_form.html", {"products": products})

            requested_by_product[pid_int] += qty_int

        if not requested_by_product:
            messages.error(request, "Add at least one item to create a bill.")
            return render(request, "billing/invoice_form.html", {"products": products})

        try:
            with transaction.atomic():
                # Lock requested product rows in sorted order to avoid deadlocks
                locked_products = {
                    p.id: p
                    for p in Product.objects.select_for_update()
                    .filter(id__in=sorted(requested_by_product.keys()))
                }

                for pid_int, total_qty in requested_by_product.items():
                    product = locked_products.get(pid_int)
                    if product is None:
                        raise ValueError("Selected product was not found.")
                    if product.stock_quantity < total_qty:
                        raise ValueError(
                            f"Insufficient stock for {product.name} "
                            f"(available: {product.stock_quantity}, requested: {total_qty})."
                        )

                invoice = None
                for attempt in range(3):
                    inv_no = f"INV-{uuid.uuid4().hex[:8].upper()}"
                    try:
                        invoice = Invoice.objects.create(
                            invoice_number=inv_no,
                            customer_name=customer_name,
                            total_amount=Decimal("0.00"),
                        )
                        break
                    except IntegrityError:
                        if attempt == 2:
                            raise

                grand_total = Decimal("0.00")
                for pid_int, total_qty in requested_by_product.items():
                    product = locked_products[pid_int]
                    unit_price = product.unit_price
                    line_total = unit_price * total_qty

                    InvoiceItem.objects.create(
                        invoice=invoice,
                        product=product,
                        quantity=total_qty,
                        unit_price=unit_price,
                        line_total=line_total,
                    )

                    product.stock_quantity -= total_qty
                    product.save(update_fields=["stock_quantity", "updated_at"])
                    grand_total += line_total

                invoice.total_amount = grand_total
                invoice.save(update_fields=["total_amount"])

            messages.success(request, f"Invoice {invoice.invoice_number} created and stock updated.")
            return redirect("invoice_detail", pk=invoice.pk)

        except ValueError as exc:
            messages.error(request, str(exc))

    return render(request, "billing/invoice_form.html", {"products": products})