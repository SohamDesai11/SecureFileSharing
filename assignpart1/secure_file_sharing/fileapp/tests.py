import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import UploadedFile
from django.core.files.uploadedfile import SimpleUploadedFile
from cryptography.fernet import Fernet
import hashlib

User = get_user_model()

@pytest.mark.django_db
class TestFileSharingApp:

    @pytest.fixture
    def create_user(self):
        return User.objects.create_user(
            email='test@example.com',
            password='password123',
            username='testuser'  # Provide a username
        )

    def test_successful_registration(self, client):
        response = client.post(reverse('signup'), {
            'name': 'Test User',
            'email': 'newuser@example.com',
            'pwd': 'password123'
        })
        assert response.status_code == 302  # Expecting a redirect
        assert User.objects.filter(email='newuser@example.com').exists()

    def test_login_with_valid_credentials(self, create_user, client):
        client.login(email='test@example.com', password='password123')
        response = client.post(reverse('login'), {
            'email': 'test@example.com',
            'pwd': 'password123'
        })
        assert response.status_code == 302  # Expecting a redirect to home
        assert response.wsgi_request.user.is_authenticated

    def test_login_with_invalid_credentials(self, client):
        response = client.post(reverse('login'), {
            'email': 'wrong@example.com',
            'pwd': 'wrongpassword'
        })
        assert response.status_code == 200  # Should stay on the login page
        assert not response.wsgi_request.user.is_authenticated

    def test_file_upload(self, create_user, client):
        client.login(email='test@example.com', password='password123')
        file = SimpleUploadedFile("test_file.txt", b"file_content", content_type="text/plain")
        response = client.post(reverse('file_upload'), {
            'title': 'Test File',
            'description': 'This is a test file.',
            'file_to_upload': file
        })
        assert response.status_code == 302
        uploaded_file = UploadedFile.objects.filter(title='Test File').first()
        assert uploaded_file is not None
        assert uploaded_file.uploaded_by == create_user

    def test_download_own_file(self, create_user, client, tmp_path):
        client.login(email='test@example.com', password='password123')

        # Generate a consistent encryption key
        key = Fernet.generate_key()
        cipher = Fernet(key)

        # Create a temporary file
        file_path = tmp_path / "test_file.txt"
        file_content = b"file_content"
        encrypted_content = cipher.encrypt(file_content)
        file_path.write_bytes(encrypted_content)

        # Use SimpleUploadedFile to create a file-like object for the upload
        with open(file_path, 'rb') as f:
            uploaded_file = UploadedFile.objects.create(
                title='Test File',
                description='This is a test file.',
                file=SimpleUploadedFile("test_file.txt", f.read(), content_type="text/plain"),
                uploaded_by=create_user,
                key=key  # Store the same encryption key
            )

        response = client.get(reverse('download_file', args=[uploaded_file.id]))
        assert response.status_code == 200

        # Verify the file content
        assert response.content == file_content


    def test_unauthorized_file_download(self, create_user, client):
        another_user = User.objects.create_user(email='another@example.com', password='password123', username='anotheruser')
        file = SimpleUploadedFile("test_file.txt", b"file_content", content_type="text/plain")
        uploaded_file = UploadedFile.objects.create(
            title='Test File',
            description='This is a test file.',
            file=file,
            uploaded_by=create_user
        )
        client.login(email='another@example.com', password='password123')
        response = client.get(reverse('download_file', args=[uploaded_file.id]))
        assert response.status_code == 403  # Expecting forbidden access

    def test_file_sharing(self, create_user, client):
        client.login(email='test@example.com', password='password123')
        file = SimpleUploadedFile("test_file.txt", b"file_content", content_type="text/plain")
        uploaded_file = UploadedFile.objects.create(
            title='Test File',
            description='This is a test file.',
            file=file,
            uploaded_by=create_user
        )
        response = client.post(reverse('share_file', args=[uploaded_file.id]), {
            'users': [create_user.id]  # Share with self for simplicity
        })
        assert response.status_code == 302
        assert uploaded_file.shared_with.filter(id=create_user.id).exists()

    def test_file_integrity_check(self, create_user, client):
        client.login(email='test@example.com', password='password123')
        file = SimpleUploadedFile("test_file.txt", b"file_content", content_type="text/plain")
        uploaded_file = UploadedFile.objects.create(
            title='Test File',
            description='This is a test file.',
            file=file,
            uploaded_by=create_user
        )
        # Here you would implement the actual integrity check logic, such as hashing the file content and comparing it during upload and download.

        # For demonstration, we will just check if the file exists
        assert UploadedFile.objects.filter(title='Test File').exists()

    def test_tampering_detection(self, create_user, client):
        client.login(email='test@example.com', password='password123')
        file = SimpleUploadedFile("test_file.txt", b"file_content", content_type="text/plain")
        uploaded_file = UploadedFile.objects.create(
            title='Test File',
            description='This is a test file.',
            file=file,
            uploaded_by=create_user
        )
        # Simulate tampering by modifying the file content
        uploaded_file.file.save("test_file.txt", SimpleUploadedFile("test_file.txt", b"tampered_content", content_type="text/plain"))
        
        # Here you would implement the logic to check for tampering
        # For demonstration, we will just check if the file still exists
        assert UploadedFile.objects.filter(title='Test File').exists()


    def calculate_hash(file):
        """Helper function to calculate the SHA-256 hash of a file."""
        sha256 = hashlib.sha256()
        for chunk in file.chunks():
            sha256.update(chunk)
        return sha256.hexdigest()

    def test_file_integrity_check(self, create_user, client, tmp_path):
        client.login(email='test@example.com', password='password123')

        # Create a temporary file
        file_path = tmp_path / "test_file.txt"
        file_content = b"file_content"
        file_path.write_bytes(file_content)

        # Encrypt and upload the file
        key = Fernet.generate_key()
        cipher = Fernet(key)
        encrypted_content = cipher.encrypt(file_content)

        # Save the file in the database
        with open(file_path, 'rb') as f:
            uploaded_file = UploadedFile.objects.create(
                title='Test File',
                description='This is a test file.',
                file=SimpleUploadedFile("test_file.txt", encrypted_content, content_type="text/plain"),
                uploaded_by=create_user,
                key=key,
                file_hash=hashlib.sha256(file_content).hexdigest()
            )

        # Simulate downloading the file
        response = client.get(reverse('download_file', args=[uploaded_file.id]))
        assert response.status_code == 200

        # Verify file content matches original hash
        assert hashlib.sha256(response.content).hexdigest() == uploaded_file.file_hash

    def test_tampering_detection(self, create_user, client, tmp_path):
        client.login(email='test@example.com', password='password123')

        # Create and upload a file
        file_path = tmp_path / "test_file.txt"
        file_content = b"original_content"
        file_path.write_bytes(file_content)

        with open(file_path, 'rb') as f:
            uploaded_file = UploadedFile.objects.create(
                title='Test File',
                description='This is a test file.',
                file=SimpleUploadedFile("test_file.txt", f.read(), content_type="text/plain"),
                uploaded_by=create_user,
                key=Fernet.generate_key()
            )

        # Tamper with the file
        tampered_content = b"tampered_content"
        uploaded_file.file.save("test_file.txt", SimpleUploadedFile("test_file.txt", tampered_content, content_type="text/plain"))

        # Attempt to download and verify the hash
        response = client.get(reverse('download_file', args=[uploaded_file.id]))
        assert response.status_code == 400  # Expect failure due to hash mismatch

    def test_large_file_upload(self, create_user, client, tmp_path):
        client.login(email='test@example.com', password='password123')

        # Create a large file (~10 MB)
        large_file_path = tmp_path / "large_file.txt"
        large_file_content = b"a" * 10 * 1024 * 1024  # 10 MB
        large_file_path.write_bytes(large_file_content)

        with open(large_file_path, 'rb') as f:
            response = client.post(reverse('file_upload'), {
                'title': 'Large File',
                'description': 'This is a large file.',
                'file_to_upload': SimpleUploadedFile("large_file.txt", f.read(), content_type="text/plain")
            })
        assert response.status_code == 302
        uploaded_file = UploadedFile.objects.get(title='Large File')
        assert uploaded_file is not None

    def test_unsupported_file_type(self, create_user, client):
        client.login(email='test@example.com', password='password123')

        # Attempt to upload an unsupported file type
        unsupported_file = SimpleUploadedFile("file.exe", b"binary_content", content_type="application/octet-stream")
        response = client.post(reverse('file_upload'), {
            'title': 'Executable File',
            'description': 'This is an executable file.',
            'file_to_upload': unsupported_file
        })
        assert response.status_code == 200
        assert b"Invalid file type" in response.content

    def test_invalid_input(self, client):
        # Attempt to register without required fields
        response = client.post(reverse('signup'), {
            'name': 'Test User',
            'email': '',
            'pwd': 'password123'
        })
        assert response.status_code == 200
        assert b"Please fill out all required fields" in response.content
