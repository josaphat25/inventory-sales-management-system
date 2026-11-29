from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory
from .models import Product, Sale, SaleItem


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "category", "buying_price", "selling_price",
                  "quantity", "low_stock_threshold"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"


class SaleItemForm(forms.ModelForm):
    quantity = forms.IntegerField(min_value=1)

    class Meta:
        model = SaleItem
        fields = ["product", "quantity"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = Product.objects.filter(quantity__gt=0)
        self.fields["product"].label_from_instance = (
            lambda p: f"{p.name} - {p.selling_price:,.0f} UGX (stock: {p.quantity})"
        )
        self.fields["product"].widget.attrs["class"] = "form-select"
        self.fields["quantity"].widget.attrs["class"] = "form-control"


class BaseSaleItemFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return
        totals = {}
        for form in self.forms:
            data = form.cleaned_data
            if not data:
                continue
            product, qty = data["product"], data["quantity"]
            totals[product] = totals.get(product, 0) + qty
        if not totals:
            raise forms.ValidationError("Add at least one product.")
        for product, qty in totals.items():
            if qty > product.quantity:
                raise forms.ValidationError(
                    f"Not enough stock for {product.name}: only {product.quantity} left."
                )


SaleItemFormSet = inlineformset_factory(
    Sale, SaleItem,
    form=SaleItemForm,
    formset=BaseSaleItemFormSet,
    extra=5,
    can_delete=False,
)