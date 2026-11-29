from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from .forms import ProductForm, SaleItemFormSet
from .models import Product, Sale, SaleItem
from .forms import ProductForm
from .models import Product
from django.db.models import DecimalField, ExpressionWrapper, F, ProtectedError, Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone


def admin_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_superuser:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
def product_list(request):
    query = request.GET.get("q", "")
    products = Product.objects.select_related("category")
    if query:
        products = products.filter(name__icontains=query)
    return render(request, "shop/product_list.html",
                  {"products": products, "query": query})


@admin_required
def product_create(request):
    form = ProductForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Product added.")
        return redirect("product_list")
    return render(request, "shop/product_form.html",
                  {"form": form, "title": "Add product"})


@admin_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if form.is_valid():
        form.save()
        messages.success(request, "Product updated.")
        return redirect("product_list")
    return render(request, "shop/product_form.html",
                  {"form": form, "title": "Edit product"})


@admin_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        try:
            product.delete()
            messages.success(request, "Product deleted.")
        except ProtectedError:
            messages.error(request, "This product appears in past sales and cannot be deleted.")
        return redirect("product_list")
    return render(request, "shop/product_confirm_delete.html", {"product": product})

@login_required
def sale_create(request):
    sale = Sale(user=request.user)
    formset = SaleItemFormSet(request.POST or None, instance=sale)

    if request.method == "POST" and formset.is_valid():
        try:
            with transaction.atomic():
                sale.save()
                total = 0
                for form in formset.forms:
                    data = form.cleaned_data
                    if not data:
                        continue
                    product, qty = data["product"], data["quantity"]
                    updated = Product.objects.filter(
                        pk=product.pk, quantity__gte=qty
                    ).update(quantity=F("quantity") - qty)
                    if not updated:
                        raise ValueError(f"Not enough stock for {product.name}.")
                    SaleItem.objects.create(
                        sale=sale, product=product,
                        quantity=qty, unit_price=product.selling_price,
                    )
                    total += qty * product.selling_price
                sale.total_amount = total
                sale.save()
        except ValueError as error:
            messages.error(request, str(error))
        else:
            messages.success(request, "Sale recorded.")
            return redirect("sale_detail", pk=sale.pk)

    return render(request, "shop/sale_form.html", {"formset": formset})


@login_required
def sale_list(request):
    sales = Sale.objects.select_related("user").order_by("-date")
    if not request.user.is_superuser:
        sales = sales.filter(user=request.user)
    return render(request, "shop/sale_list.html", {"sales": sales})


@login_required
def sale_detail(request, pk):
    sale = get_object_or_404(
        Sale.objects.select_related("user").prefetch_related("items__product"), pk=pk
    )
    if not request.user.is_superuser and sale.user != request.user:
        raise PermissionDenied
    return render(request, "shop/sale_detail.html", {"sale": sale})

@admin_required
def dashboard(request):
    today = timezone.localdate()

    sales_today = Sale.objects.filter(date__date=today).aggregate(t=Sum("total_amount"))["t"] or 0
    month_sales = Sale.objects.filter(
        date__year=today.year, date__month=today.month
    ).aggregate(t=Sum("total_amount"))["t"] or 0

    profit_expr = ExpressionWrapper(
        F("quantity") * (F("unit_price") - F("product__buying_price")),
        output_field=DecimalField(max_digits=14, decimal_places=2),
    )
    month_profit = SaleItem.objects.filter(
        sale__date__year=today.year, sale__date__month=today.month
    ).aggregate(p=Sum(profit_expr))["p"] or 0

    top_products = (
        SaleItem.objects.values("product__name")
        .annotate(units=Sum("quantity"))
        .order_by("-units")[:5]
    )

    low_stock = Product.objects.filter(
        quantity__lte=F("low_stock_threshold")
    ).order_by("quantity")

    monthly = (
        Sale.objects.annotate(month=TruncMonth("date"))
        .values("month")
        .annotate(total=Sum("total_amount"))
        .order_by("month")
    )
    monthly = list(monthly)[-6:]
    chart_labels = [m["month"].strftime("%b %Y") for m in monthly]
    chart_values = [float(m["total"]) for m in monthly]

    return render(request, "shop/dashboard.html", {
        "sales_today": sales_today,
        "month_sales": month_sales,
        "month_profit": month_profit,
        "top_products": top_products,
        "low_stock": low_stock,
        "chart_labels": chart_labels,
        "chart_values": chart_values,
    })