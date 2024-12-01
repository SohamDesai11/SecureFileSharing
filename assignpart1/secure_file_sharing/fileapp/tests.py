import pytest
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from fileapp.models import UploadedFile
import hashlib

# User Registration and Authentication Tests
@pytest.mark.django_db
def test_successful_registration(client):
    response = client.post('/signup/', {
        'name': 'Test User',
        'email': 'testuser@example.com',
        'pwd': 'securepassword',
    })
    assert response.status_code == 302  # Redirects after successful registration
    assert User.objects.filter(email='testuser@example.com').exists()

@pytest.mark.django_db
def test_registration_existing_email(client):
    User.objects.create_user(username='testuser@example.com', email='testuser@example.com', password='securepassword')
    response = client.post('/signup/', {
        'name': 'Another User',
        'email': 'testuser@example.com',
        'pwd': 'anotherpassword',
    })
    assert response.status_code == 200
    assert b'Email already exists' in response.content

@pytest.mark.django_db
def test_login_valid_credentials(client):
    User.objects.create_user(username='testuser@example.com', email='testuser@example.com', password='securepassword')
    response = client.post('/login/', {'email': 'testuser@example.com', 'pwd': 'securepassword'})
    assert response.status_code == 302  # Redirects on successful login

@pytest.mark.django_db
def test_login_invalid_credentials(client):
    response = client.post('/login/', {'email': 'wrong@example.com', 'pwd': 'wrongpassword'})
    assert response.status_code == 200  # Returns login page
    assert b'Invalid email or password' in response.content

# File Upload and Download Tests
@pytest.mark.django_db
def test_file_upload_authenticated_user(client, django_user_model):
    user = django_user_model.objects.create_user(email='testuser@example.com', password='securepassword')
    client.login(username='testuser@example.com', password='securepassword')
    
    file_data = SimpleUploadedFile("test_image.jpg", b"image_content", content_type="image/jpeg")
    response = client.post('/file_upload/', {
        'title': 'Test Image',
        'description': 'An image file.',
        'file_to_upload': file_data,
    })
    assert response.status_code == 302
    assert UploadedFile.objects.filter(title='Test Image').exists()

@pytest.mark.django_db
def test_unauthenticated_file_upload(client):
    file_data = SimpleUploadedFile("test_image.jpg", b"image_content", content_type="image/jpeg")
    response = client.post('/file_upload/', {
        'title': 'Test Image',
        'description': 'An image file.',
        'file_to_upload': file_data,
    })
    assert response.status_code == 302  # Redirects to login

# File Sharing Tests
@pytest.mark.django_db
def test_file_sharing_with_authorized_user(client, django_user_model):
    owner = django_user_model.objects.create_user(email='owner@example.com', password='securepassword')
    recipient = django_user_model.objects.create_user(email='recipient@example.com', password='securepassword')

    file = UploadedFile.objects.create(
        title="Shared File",
        description="File to share.",
        uploaded_by=owner,
        file="path/to/file"
    )
    client.login(username='owner@example.com', password='securepassword')
    response = client.post(f'/share_file/{file.id}/', {'users': [recipient.id]})
    assert response.status_code == 302
    assert recipient in file.shared_with.all()

# File Integrity Tests
@pytest.mark.django_db
def test_file_integrity_on_upload_and_download(client, django_user_model):
    user = django_user_model.objects.create_user(email='testuser@example.com', password='securepassword')
    client.login(username='testuser@example.com', password='securepassword')

    file_data = SimpleUploadedFile("test_image.jpg", b"original_content", content_type="image/jpeg")
    response = client.post('/file_upload/', {
        'title': 'Integrity File',
        'description': 'A file for integrity testing.',
        'file_to_upload': file_data,
    })

    uploaded_file = UploadedFile.objects.get(title='Integrity File')
    with open(uploaded_file.file.path, 'rb') as f:
        file_hash = hashlib.sha256(f.read()).hexdigest()

    assert file_hash == hashlib.sha256(b"original_content").hexdigest()
