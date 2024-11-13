from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from django.http import HttpResponse

def home(request):
    return render(request, "home.html")

def login(request):
    if request.method == "POST":
        # Handle login logic here
        return redirect("home")
    return render(request, "login.html")

def signup(request):
    if request.method == "POST":
        # Handle signup logic here
        return redirect("home")
    return render(request, "signup.html")

def file_upload(request):
    if request.method == "POST":
        # Handle file upload logic here
        return HttpResponse("File uploaded successfully")
    return render(request, "file_upload.html")