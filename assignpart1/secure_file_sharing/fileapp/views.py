# File Name: views.py
# Group Number: 10
# Group Members Names : Soham Desai, Cody Cartwright
# Group Members Seneca Email : ccartwright4@myseneca.ca, sdesai43@myseneca.ca
# Date : 11/20/2024
# Authenticity Declaration :
# I declare this submission is the result of our group work and has not been
# shared with any other groups/students or 3rd party content provider. This submitted
# piece of work is entirely of my own creation.


#Required Django's import
import logging
import os
from cryptography.fernet import Fernet, InvalidToken
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.hashers import make_password 
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from .models import CustomUser, UploadedFile
from django.core.files.uploadedfile import SimpleUploadedFile
import hashlib


#configure loggin
logger = logging.getLogger(__name__)

#Home page view
def home(request):
    #Render the home page
    return render(request, 'home.html')

def signup(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('pwd')

        # Validate input fields
        if not name or not email:
            messages.error(request, 'Please fill out all required fields.')
            return render(request, 'signup.html')  # Render the same page with an error

        # Check if the email already exists
        if CustomUser .objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return render(request, 'signup.html')  # Render the same page with an error

        # Create a new user
        user = CustomUser .objects.create(
            username=email,  # Using email as username
            email=email,
            name=name,
            password=make_password(password)  # Encrypt the password
        )

        # Authenticate the user and log them in
        authenticated_user = authenticate(request, username=email, password=password)
        if authenticated_user:
            login(request, authenticated_user)
            messages.success(request, 'Account created successfully!')  # Optional success message
            return redirect('home')  # Redirect to home after successful signup
        else:
            messages.error(request, 'Unable to log in. Please try again.')

    # Render the signup page for GET requests
    return render(request, 'signup.html')

#Login page view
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


#Logout page view
def logout_view(request):
    logout(request)
    return redirect("home")


@login_required
def file_upload(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        file = request.FILES.get('file_to_upload')

        if not file:
            messages.error(request, 'No file was uploaded.')
            return render(request, 'file_upload.html')  # Render the same page with an error

        if not is_valid_file_type(file):
            messages.error(request, 'Invalid file type. Only specific file types are allowed.')
            return render(request, 'file_upload.html')  # Render the same page with an error

        if title and description and file:
            # Generate a key for encryption
            key = Fernet.generate_key()
            cipher = Fernet(key)

            # Read the file and encrypt it
            file_data = file.read()
            encrypted_file_data = cipher.encrypt(file_data)

            # Save the encrypted file to the database
            uploaded_file = UploadedFile.objects.create(
                title=title,
                description=description,
                uploaded_by=request.user,
                key=key  # Save the encryption key
            )
            uploaded_file.file.save(file.name, SimpleUploadedFile(file.name, encrypted_file_data, content_type=file.content_type))
            uploaded_file.file_hash = hashlib.sha256(encrypted_file_data).hexdigest()  # Store the hash of the encrypted data
            uploaded_file.save()

            messages.success(request, 'File uploaded successfully!')
            return redirect('file_upload')

    # If GET request, render the upload page
    uploaded_files = UploadedFile.objects.filter(uploaded_by=request.user).order_by('-uploaded_at')
    return render(request, 'file_upload.html', {'uploaded_files': uploaded_files})



def is_valid_file_type(file):
    valid_extensions = ['.txt', '.jpg', '.jpeg', '.png', '.gif']  # Add valid types
    ext = os.path.splitext(file.name)[1].lower()
    return ext in valid_extensions





@login_required
def download_file(request, file_id):
    try:
        uploaded_file = get_object_or_404(UploadedFile, id=file_id)

        # Check permissions
        if uploaded_file.uploaded_by != request.user and not uploaded_file.shared_with.filter(id=request.user.id).exists():
            logger.warning(f"Permission denied for user {request.user.email} to download file ID {file_id}")
            return HttpResponse("You do not have permission to download this file.", status=403)

        if not uploaded_file.file or not os.path.exists(uploaded_file.file.path):
            logger.error(f"File not found for {uploaded_file.title}")
            return HttpResponse("File not found on the server.", status=404)

        # Decrypt the file
        with open(uploaded_file.file.path, 'rb') as file:
            encrypted_content = file.read()
        cipher = Fernet(uploaded_file.key)
        decrypted_content = cipher.decrypt(encrypted_content)

        # Return the decrypted file
        response = HttpResponse(decrypted_content, content_type='application/octet-stream')
        response['Content-Disposition'] = f'attachment; filename="{uploaded_file.title}"'
        return response

    except InvalidToken:
        logger.error(f"Decryption failed for file {file_id}")
        return HttpResponse("Decryption failed. The file may be corrupted.", status=400)
    except Exception as e:
        logger.error(f"Unexpected error in download_file: {e}")
        return HttpResponse(f"An error occurred: {e}", status=500)


# Configure logging for this module
logger = logging.getLogger(__name__)

@login_required
def share_file(request, file_id):
    uploaded_file = get_object_or_404(UploadedFile, id=file_id)
    users = CustomUser .objects.exclude(id=request.user.id)  # Get all users except the current one

    if request.method == 'POST':
        selected_users_ids = request.POST.getlist('users')
        logger.debug(f"Selected user IDs for sharing: {selected_users_ids}")  # Log selected user IDs
        
        if selected_users_ids:
            # Add users to the shared_with field
            uploaded_file.shared_with.add(*selected_users_ids)
            messages.success(request, 'File shared successfully with selected users.')  # Success message
            logger.debug(f"File {file_id} shared with users: {selected_users_ids}")
        else:
            messages.error(request, 'No users selected to share the file with.')
        
        return redirect('file_upload')

    return render(request, 'share_file.html', {'file': uploaded_file, 'users': users})

@login_required  # Decorator to ensure only logged-in users can access this view
def my_files(request):
    # Retrieve all files uploaded by the current user, ordered by upload time (newest first)
    uploaded_files = UploadedFile.objects.filter(uploaded_by=request.user).order_by('-uploaded_at')
    
    # Retrieve all files shared with the current user, ordered by upload time (newest first)
    shared_files = UploadedFile.objects.filter(shared_with=request.user).order_by('-uploaded_at')
    
    # Log debug information: user email and count of uploaded and shared files
    logger.debug(f"User {request.user.email} - Uploaded files: {uploaded_files.count()}, Shared files: {shared_files.count()}")
    
    # Render the 'my_files.html' template with the context containing uploaded and shared files
    return render(request, 'my_files.html', {
        'uploaded_files': uploaded_files,  # Pass the uploaded files queryset to the template
        'shared_files': shared_files,      # Pass the shared files queryset to the template
    })

@login_required
def shared_files(request):
    # Fetch the files shared with the current user
    files = UploadedFile.objects.filter(shared_with=request.user).order_by('-uploaded_at')
    return render(request, 'shared_file.html', {'files': files})
