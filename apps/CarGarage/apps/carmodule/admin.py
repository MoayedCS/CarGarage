from django.contrib import admin
from .models import Branch, Car, Customer, Rental

admin.site.register(Branch)
admin.site.register(Car)
admin.site.register(Customer)
admin.site.register(Rental)
