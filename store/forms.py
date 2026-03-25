from django import forms
from .models import Product
from django.forms import modelformset_factory

class BillItemForm(forms.ModelForm):
    quantity = forms.IntegerField(min_value=0, required=False, initial=0)

    class Meta:
        model = Product
        fields = ['quantity']

BillItemFormSet = modelformset_factory(Product, form=BillItemForm, extra=0, can_delete=False)

