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
from django.shortcuts import get_object_or_404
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

    # Fetch the user's uploaded files
    uploaded_files = UploadedFile.objects.filter(uploaded_by=request.user).order_by('-uploaded_at')
    
    return render(request, 'file_upload.html', {'uploaded_files': uploaded_files})



#Today's implementation
import logging
logger = logging.getLogger(__name__)

@login_required
def download_file(request, file_id):
    try:
        # Fetch the file, ensuring it belongs to the current user
        uploaded_file = get_object_or_404(UploadedFile, id=file_id)
        
        # Check if the current user has permission to download this file
        if uploaded_file.uploaded_by != request.user:
            raise PermissionDenied("You do not have permission to download this file.")

        logger.info(f"Attempting to download file: {uploaded_file.title}")
        
        # Check if the file exists using Django's storage system
        if not uploaded_file.file.storage.exists(uploaded_file.file.name):
            logger.error(f"File not found: {uploaded_file.file.name}")
            return HttpResponse("File not found on the server.", status=404)
        
        # Open the file using Django's storage system
        file_content = uploaded_file.file.read()
        
        # Attempt to decrypt the file
        try:
            cipher = Fernet(uploaded_file.key)
            decrypted_data = cipher.decrypt(file_content)
        except InvalidToken:
            logger.error(f"Decryption failed for file: {uploaded_file.title}")
            return HttpResponse("Decryption failed. The file may be corrupted.", status=400)
        except Exception as e:
            logger.error(f"Unexpected error processing file {uploaded_file.title}: {str(e)}")
            return HttpResponse(f"An unexpected error occurred: {str(e)}", status=500)
        
        # Serve the decrypted file
        response = HttpResponse(decrypted_data, content_type='application/octet-stream')
        response['Content-Disposition'] = f'attachment; filename="{uploaded_file.title}"'
        return response

    except PermissionDenied as e:
        logger.warning(f"Permission denied for file ID {file_id}: {str(e)}")
        return HttpResponse("You do not have permission to download this file.", status=403)
    except UploadedFile.DoesNotExist:
        logger.warning(f"Attempted to access non-existent file with ID: {file_id}")
        return HttpResponse("File not found.", status=404)
    except Exception as e:
        logger.error(f"Unexpected error in download_file: {str(e)}")
        return HttpResponse(f"An unexpected error occurred: {str(e)}", status=500)