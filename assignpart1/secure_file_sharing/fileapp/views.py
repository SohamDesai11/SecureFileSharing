from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth import logout
from .models import CustomUser
from django.contrib.auth.hashers import make_password
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from .models import UploadedFile
from django.contrib import messages

def home(request):
    return render(request, 'home.html')

def signup(request):
    if request.method == 'POST':
        name = request.POST['name']
        email = request.POST['email']
        password = request.POST['pwd']

        if CustomUser.objects.filter(email=email).exists():
            return render(request, 'signup.html', {'error': 'Email already exists'})

        user = CustomUser.objects.create(
            username=email,  # Using email as username
            email=email,
            name=name,
            password=make_password(password)
        )

        # Use authenticate before login
        authenticated_user = authenticate(request, username=email, password=password)
        if authenticated_user is not None:
            login(request, authenticated_user)
            return redirect('home')
        else:
            return render(request, 'signup.html', {'error': 'Unable to log in'})

    return render(request, 'signup.html')


def login_view(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['pwd']
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')  # Redirect to home page after successful login
        else:
            messages.error(request, 'Invalid email or password')
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect("home")

@login_required
def file_upload(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        file = request.FILES.get('file_to_upload')
        
        if title and description and file:
            UploadedFile.objects.create(
                title=title,
                description=description,
                file=file,
                uploaded_by=request.user
            )
            messages.success(request, 'File uploaded successfully!')
            return redirect('file_upload')
        else:
            messages.error(request, 'Please fill all fields and select a file.')
    
    return render(request, 'file_upload.html')