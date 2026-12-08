from django.conf.locale import fr
from django.shortcuts import render , redirect
from .models import Car , Branch
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.db import models
from django.db.models import Sum, Avg, Max, Min , Count
from django.shortcuts import render
from .forms import CarForm
from .forms import CarSearchForm

# Create your views here.
@login_required
def cars_list(request):
    cars = Car.objects.select_related('branch').all()
    return render(request, 'carmodule/cars_list.html', {'cars': cars})
@login_required
def cheap_cars(request):
    cars = Car.objects.select_related('branch').filter(Q(price__lte=150))
    return render(request, 'carmodule/cheap_cars.html', {'cars': cars})
@login_required
def search2_cars(request):
      query = (Q(year_gte=2020 )& (Q(model_name__icontains='to')| Q(brand__icontains='to')))
      cars = Car.objects.select_related('branch').filter(query)
      return render(request, 'carmodule/search2_cars.html', {'cars': cars})
@login_required
def sorted_cars(request):
    cars = Car.objects.select_related('branch').order_by('-daily_price')
    return render(request, 'carmodule/sorted_cars.html', {'cars': cars})
@login_required
def stats(request):
     total_cars = Car.objects.count()
     total_daily_price = Car.objects.aggregate(total_price=models.Sum('daily_price'))['total_price']
     average_daily_price = Car.objects.aggregate(average_price=models.Avg('daily_price'))['average_price']
     highest_daily_price = Car.objects.aggregate(highest_price=models.Max('daily_price'))['highest_price']
     lowest_daily_price = Car.objects.aggregate(lowest_price=models.Min('daily_price'))['lowest_price']
     return render(request, 'carmodule/stats.html', {
        'total_cars': total_cars,
        'total_daily_price': total_daily_price,
        'average_daily_price': average_daily_price,
        'highest_daily_price': highest_daily_price,
        'lowest_daily_price': lowest_daily_price,
        })
@login_required
def branches_list(request):
    branches = Branch.objects.annotate(car_count=Count('cars')).order_by('id')
    return render(request, 'carmodule/branches_list.html', {'branches': branches})
@login_required
def add_car(request):
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('cars_list')
    else:
        form = CarForm()
    return render(request, 'carmodule/add_car.html', {'form': form})
def edit_car(request, car_id):
    ##edit an existing car. Editing must update the record, not create a new one.
    car = Car.objects.get(id=car_id)
    if request.method == 'POST':
        form = CarForm(request.POST,request.FILES,instance=car)
        if form.is_valid():
            form.save()
            return redirect('cars_list')
    else:
        form = CarForm(instance=car)
    return render(request, 'carmodule/edit_car.html', {'form': form, 'car': car})
#delete a car and return to the list.
@login_required
def delete_car(request, car_id):
    car = Car.objects.get(id=car_id)
    car.delete()
    return redirect('cars_list')
@login_required
def car_search(request):
    car = Car.objects.none()
    searched = False
    if request.method == 'POST':
        form = CarSearchForm(request.POST)
        searched = True
        if form.is_valid():
            keyword = form.cleaned_data['keyword']
            search_model = form.cleaned_data['search_model']
            search_brand = form.cleaned_data['search_brand']
        if keyword:
            q_filter=Q()
            if search_model:
                q_filter |= Q(model_name__icontains=keyword)
            if search_brand:
                q_filter |= Q(brand__icontains=keyword)
            car = Car.objects.select_related('branch').filter(q_filter)
    else:
        form = CarSearchForm()
    return render(request, 'carmodule/car_search.html', {'form': form, 'car': car, 'searched': searched})
