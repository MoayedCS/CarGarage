from django.shortcuts import render
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm , AuthenticationForm
import django.contrib.messages as message
# Create your views here.
def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            message.success(request, "Registration successful. You can now log in.")
            return render(request, 'usermodule/register_success.html')

    else:
        form = UserCreationForm()
    return render(request, 'usermodule/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                message.success(request, f"Welcome, {username}!")
                return render(request, 'usermodule/login_success.html', {'username': username})
        message.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'usermodule/login.html', {'form': form})

def logout_view(request):
    logout(request)
    message.success(request, "You have been logged out.")
    return render(request, 'usermodule/logout_success.html')
