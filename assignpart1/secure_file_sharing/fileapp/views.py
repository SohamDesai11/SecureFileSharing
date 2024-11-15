from django.shortcuts import render, redirect
from django.http import HttpResponse, Http404
from django.contrib.auth import logout
from .models import CustomUser
from django.contrib.auth.hashers import make_password
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from .models import UploadedFile
from django.contrib import messages
from cryptography.fernet import Fernet
import os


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

#Cody's Code
# @login_required
# def file_upload(request):
#     if request.method == 'POST':
#         title = request.POST.get('title')
#         description = request.POST.get('description')
#         file = request.FILES.get('file_to_upload')
        
#         if title and description and file:
#             UploadedFile.objects.create(
#                 title=title,
#                 description=description,
#                 file=file,
#                 uploaded_by=request.user
#             )
#             messages.success(request, 'File uploaded successfully!')
#             return redirect('file_upload')
#         else:
#             messages.error(request, 'Please fill all fields and select a file.')
    
#     return render(request, 'file_upload.html')

#Soham's Code
# @login_required
# def file_upload(request):
#     if request.method == 'POST':
#         title = request.POST.get('title')
#         description = request.POST.get('description')
#         file = request.FILES.get('file_to_upload')

#         if title and description and file:
#             # Generate a key for encryption
#             key = Fernet.generate_key()
#             cipher = Fernet(key)

#             # Read the file and encrypt it
#             file_data = file.read()
#             encrypted_file_data = cipher.encrypt(file_data)

#             # Save the encrypted file to a temporary location
#             temp_file_path = os.path.join('uploads/', file.name)
#             with open(temp_file_path, 'wb') as temp_file:
#                 temp_file.write(encrypted_file_data)

#             # Create an UploadedFile instance
#             uploaded_file = UploadedFile.objects.create(
#                 title=title,
#                 description=description,
#                 file=temp_file_path,
#                 uploaded_by=request.user,
#                 key=key  # Save the encryption key
#             )
#             messages.success(request, 'File uploaded successfully!')
#             return redirect('file_upload')
#         else:
#             messages.error(request, 'Please fill all fields and select a file.')

#     return render(request, 'file_upload.html')

@login_required
def file_upload(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        file = request.FILES.get('file_to_upload')

        if title and description and file:
            # Generate a key for encryption
            key = Fernet.generate_key()
            cipher = Fernet(key)

            # Read the file and encrypt it
            file_data = file.read()
            encrypted_file_data = cipher.encrypt(file_data)

            # Ensure the uploads directory exists
            upload_dir = 'uploads/'
            os.makedirs(upload_dir, exist_ok=True)

            # Save the encrypted file to the uploads directory
            temp_file_path = os.path.join(upload_dir, file.name)
            with open(temp_file_path, 'wb') as temp_file:
                temp_file.write(encrypted_file_data)

            # Create an UploadedFile instance
            uploaded_file = UploadedFile.objects.create(
                title=title,
                description=description,
                file=temp_file_path,
                uploaded_by=request.user,
                key=key  # Save the encryption key
            )
            messages.success(request, 'File uploaded successfully!')
            return redirect('file_upload')
        else:
            messages.error(request, 'Please fill all fields and select a file.')

    return render(request, 'file_upload.html')



#Today's implementation
@login_required
def download_file(request, file_id):
    try:
        uploaded_file = UploadedFile.objects.get(id=file_id, uploaded_by=request.user)
    except UploadedFile.DoesNotExist:
        raise Http404("File not found or you do not have permission to access this file")

    try:
        cipher = Fernet(uploaded_file.key)
        with open(uploaded_file.file.path, 'rb') as encrypted_file:
            encrypted_data = encrypted_file.read()
        decrypted_data = cipher.decrypt(encrypted_data)
    except Exception as e:
        raise Http404("Failed to decrypt the file. Contact support.")

    # Use FileResponse for efficient streaming
    response = HttpResponse(decrypted_data, content_type='application/octet-stream')
    response['Content-Disposition'] = f'attachment; filename="{uploaded_file.title}"'
    return response
