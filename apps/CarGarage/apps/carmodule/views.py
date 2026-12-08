from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Max, Min, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CarForm, CarSearchForm
from .models import Branch, Car


@login_required
def cars_list(request):
    cars = Car.objects.select_related('branch').all()
    return render(request, 'carmodule/cars_list.html', {'cars': cars})


@login_required
def cheap_cars(request):
    cars = Car.objects.select_related('branch').filter(Q(daily_price__lte=150))
    return render(request, 'carmodule/cheap_cars.html', {'cars': cars})


@login_required
def search2_cars(request):
    query = Q(year__gt=2020) & (
        Q(model_name__icontains='to') | Q(brand__icontains='to')
    )
    cars = Car.objects.select_related('branch').filter(query)
    return render(request, 'carmodule/search2_cars.html', {'cars': cars})


@login_required
def sorted_cars(request):
    cars = Car.objects.select_related('branch').order_by('-daily_price')
    return render(request, 'carmodule/sorted_cars.html', {'cars': cars})


@login_required
def stats(request):
    price_stats = Car.objects.aggregate(
        total_price=Sum('daily_price'),
        average_price=Avg('daily_price'),
        highest_price=Max('daily_price'),
        lowest_price=Min('daily_price'),
    )
    return render(request, 'carmodule/stats.html', {
        'total_cars': Car.objects.count(),
        'total_daily_price': price_stats['total_price'],
        'average_daily_price': price_stats['average_price'],
        'highest_daily_price': price_stats['highest_price'],
        'lowest_daily_price': price_stats['lowest_price'],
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
            messages.success(request, 'Car added successfully.')
            return redirect('cars_list')
    else:
        form = CarForm()
    return render(request, 'carmodule/add_car.html', {
        'form': form,
        'form_title': 'Add Car',
        'submit_label': 'Add car',
    })


@login_required
def edit_car(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES, instance=car)
        if form.is_valid():
            form.save()
            messages.success(request, 'Car updated successfully.')
            return redirect('cars_list')
    else:
        form = CarForm(instance=car)
    return render(request, 'carmodule/edit_car.html', {
        'form': form,
        'car': car,
        'form_title': 'Edit Car',
        'submit_label': 'Save changes',
    })


@login_required
def delete_car(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    if request.method == 'POST':
        car.delete()
        messages.success(request, 'Car deleted successfully.')
        return redirect('cars_list')
    return render(request, 'carmodule/car_confirm_delete.html', {'car': car})


@login_required
def car_search(request):
    cars = Car.objects.none()
    searched = request.method == 'POST'
    if searched:
        form = CarSearchForm(request.POST)
        if form.is_valid():
            keyword = form.cleaned_data['keyword']
            search_model = form.cleaned_data['search_model']
            search_brand = form.cleaned_data['search_brand']
            if keyword and (search_model or search_brand):
                query = Q()
                if search_model:
                    query |= Q(model_name__icontains=keyword)
                if search_brand:
                    query |= Q(brand__icontains=keyword)
                cars = Car.objects.select_related('branch').filter(query)
    else:
        form = CarSearchForm()
    return render(request, 'carmodule/car_search.html', {
        'form': form,
        'cars': cars,
        'searched': searched,
    })
