# File Name: urls.py
# Group Number: 10
# Group Members Names : Soham Desai, Cody Cartwright
# Group Members Seneca Email : ccartwright4@myseneca.ca, sdesai43@myseneca.ca
# Date : 11/20/2024
# Authenticity Declaration :
# I declare this submission is the result of our group work and has not been
# shared with any other groups/students or 3rd party content provider. This submitted
# piece of work is entirely of my own creation.

"""
URL configuration for secure_file_sharing project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

# from django.contrib import admin
# from django.urls import path
# from secure_file_sharing import views

#Required Django's Import
from django.contrib import admin
from django.urls import path
from fileapp import views  
from django.urls import path, include
from django.conf import settings  # Import settings
from django.conf.urls.static import static  # Import static for serving media files in development



urlpatterns = [
    #Admin site URL
    path('admin/', admin.site.urls),
    #Homepage view accessible via the root URL
    path('', views.home, name='home'),
    #Alternative URL for the homepage
    path('home/', views.home, name='home_alt'), 
    #User signup page
    path('signup/', views.signup, name='signup'),
    path('', include('fileapp.urls')),
    #Login page
    path('login/', views.login_view, name='login'),

    #Logout page functionality
    path('logout/', views.logout_view, name='logout'),

    #File Upload Page
    path('file_upload/', views.file_upload, name='file_upload'),
     #Custom login URL for Django's Authentication system
    path('accounts/login/', views.login_view, name='login'),

    #Additional URL for file uploads
    path('upload/', views.file_upload, name='file_upload'),

    #URL for downloading a file by it's id
    path('download/<int:file_id>/', views.download_file, name='download_file'),
    
    #URL for sharing a file by it's ID
    path('share/<int:file_id>/', views.share_file, name='share_file'),
    #URL to view files that is shared with the user
    path('shared_files/', views.shared_files, name='shared_files'),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
