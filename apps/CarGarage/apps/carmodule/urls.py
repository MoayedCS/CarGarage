from django.urls import path
from . import views

urlpatterns = [
    path('list/', views.cars_list, name='cars_list'),
    path('cheap/', views.cheap_cars, name='cheap_cars'),
    path('search2/', views.search2_cars, name='search_cars'),
    path('search/', views.car_search, name='car_search'),
    path('sorted/', views.sorted_cars, name='sorted_cars'),
    path('stats/', views.stats, name='stats'),
    path('branches/', views.branches_list, name='branches_list'),
    path('add/', views.add_car, name='add_car'),
    path('edit/<int:car_id>/', views.edit_car, name='edit_car'),
    path('delete/<int:car_id>/', views.delete_car, name='delete_car'),
]
