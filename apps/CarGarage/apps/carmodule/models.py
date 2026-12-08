from django.db import models

# Create your models here.
class Branch (models.Model):
    city = models.CharField(max_length=100)

    def __str__(self):
        return self.city
class Car(models.Model):
     model_name = models.CharField(max_length=100)
     brand = models.CharField(max_length=50)
     branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='cars')
     daily_price = models.FloatField(default=0.0)
     year = models.SmallIntegerField(default=1885)
     image = models.ImageField(upload_to='car_images/', null=True, blank=True)
     def __str__(self):
         return f"{self.brand} {self.model_name} ({self.year})"

class Customer(models.Model):
      full_name = models.CharField(max_length=100)
      phone = models.CharField(max_length=15)

      def __str__(self):
          return self.full_name

class Rental(models.Model):
     car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='rentals')
     customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='rentals')
     days = models.SmallIntegerField(default=1)

     def __str__(self):
         return f"Rental of {self.car} by {self.customer} for {self.days} days"