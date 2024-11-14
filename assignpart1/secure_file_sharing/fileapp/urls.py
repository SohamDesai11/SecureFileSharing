from django.urls import path
from . import views
from django.contrib import admin
from django.urls import path, include
from django.conf import settings  # Import settings
from django.conf.urls.static import static  # Import static for serving media files in development


urlpatterns = [
    path('', views.home, name='home'),
  
]
