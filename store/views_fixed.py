from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, FormView
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import HttpResponse
from django.db import transaction
from decimal import Decimal
from .models import Product
from .forms import BillItemFormSet

class ProductListView(ListView):
    model = Product
    template_name = 'store/product_list.html'
    context_object_name = 'products'

class BillCreateView(FormView):
    template_name = 'store/bill_form.html'
    success_url = reverse_lazy('product_list')

    def get_form_class(self):
        from .forms import BillItemFormSet
        return BillItemFormSet

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['queryset'] = Product.objects.filter(stock_quantity__gt=0)
        return kwargs

    def form_valid(self, form):
        with transaction.atomic():
            total = Decimal(0)
            bill_items = []
            for f in form:
                if f.cleaned_data and f.cleaned_data.get('quantity', 0) > 0:
                    product_pk = f.instance.pk
                    product = Product.objects.get(pk=product_pk)
                    quantity = f.cleaned_data['quantity']
                    if product.stock_quantity < quantity:
                        messages.error(self.request, f'Not enough stock for {f.instance.name} (only {product.stock_quantity} available)')
                        return self.form_invalid(form)
                    product.stock_quantity -= quantity
                    product.save(update_fields=['stock_quantity'])
                    subtotal = product.price * quantity
                    total += subtotal
                    bill_items.append({
                        'name': product.name,
                        'quantity': quantity,
                        'price': product.price,
                        'subtotal': subtotal,
                    })

            if total > 0:
                context = {
                    'bill_items': bill_items,
                    'total': total,
                }
                messages.success(self.request, f'Bill generated! Total: ${total}. Print or save this page.')
                return render(self.request, 'store/bill_success.html', context)
            else:
                messages.error(self.request, "No items selected. Enter quantity >0 for at least one product.")
                return self.form_invalid(form)
