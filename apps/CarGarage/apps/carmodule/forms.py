from .models import Branch, Car, Customer, Rental
from django import forms


class BranchForm(forms.ModelForm):
    class Meta:
        model = Branch
        fields = ['city']
class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ['model_name', 'brand', 'branch', 'daily_price', 'year', 'image']
class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['full_name', 'phone']
class CarSearchForm(forms.Form):
    keyword = forms.CharField(max_length=100, required=False, label='Search by Model Name')
    search_model = forms.BooleanField(required=False, label='Search by Model Name')
    search_brand = forms.BooleanField(required=False, label='Search by Brand')