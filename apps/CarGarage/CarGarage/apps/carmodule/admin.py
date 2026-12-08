from email.headerregistry import Group
from django.contrib import admin
from apps.CarGarage.CarGarage.apps.carmodule.models import Branch, Car, Customer, Rental

# Register your models here.
admin.site.register(Branch)
admin.site.register(Car)
admin.site.register(Customer)
admin.site.register(Rental)
