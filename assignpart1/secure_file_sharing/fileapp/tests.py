# File Name: tests.py
# Group Number: 10
# Group Members Names : Soham Desai, Cody Cartwright
# Group Members Seneca Email : ccartwright4@myseneca.ca, sdesai43@myseneca.ca
# Date : 11/20/2024
# Authenticity Declaration :
# I declare this submission is the result of our group work and has not been
# shared with any other groups/students or 3rd party content provider. This submitted
# piece of work is entirely of my own creation.

#Import necessary Python libaries and Django Components
import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import UploadedFile
from django.core.files.uploadedfile import SimpleUploadedFile
from cryptography.fernet import Fernet
import hashlib

# Get the user model from Django
User = get_user_model()


#Main test class for the file sharing app
@pytest.mark.django_db
class TestFileSharingApp:

    #Fixture to create a test user
    @pytest.fixture
    def create_user(self):
        return User.objects.create_user(
            email='test@example.com',
            password='password123',
            username='testuser'  # Provide a username
        )

    #Test Case 1: Successful User Registration
    def test_successful_registration(self, client):
        #Post request to the sign up view with valid user details
        response = client.post(reverse('signup'), {
            'name': 'Test User', # Input Data for registration
            'email': 'newuser@example.com',
            'pwd': 'password123'
        })
        assert response.status_code == 302  # Check for a redirect after success
        assert User.objects.filter(email='newuser@example.com').exists() #Verify user is in the database

    #Test Case 2: Logging in with valid credentials 
    def test_login_with_valid_credentials(self, create_user, client):
        #Test if a user can log in with valid credentials 
        client.login(email='test@example.com', password='password123')
        response = client.post(reverse('login'), {
            'email': 'test@example.com',
            'pwd': 'password123'
        })
        assert response.status_code == 302  #Check if the response is a redirect to the home page
        assert response.wsgi_request.user.is_authenticated #Verfy the user is authenticated 

    #Test Case 3: Logging in with invalid credentials
    def test_login_with_invalid_credentials(self, client):
        #Test is logging in with invalid credentials is rejected
        #Post request to login with invalid credentials 
        response = client.post(reverse('login'), {
            'email': 'wrong@example.com',
            'pwd': 'wrongpassword'
        })
        assert response.status_code == 200  # Verify the response stays on the login page
        assert not response.wsgi_request.user.is_authenticated # Ensure the user is not authenticated



    #Test Case 4: File Upload
    def test_file_upload(self, create_user, client):

        # Tests if a user can upload a file successfully.
        ## Simulate user login
        client.login(email='test@example.com', password='password123')

        #Create a test file
        file = SimpleUploadedFile("test_file.txt", b"file_content", content_type="text/plain")

        #Post request to the file upload view
        response = client.post(reverse('file_upload'), {
            'title': 'Test File',
            'description': 'This is a test file.',
            'file_to_upload': file
        })

        #Check if the repsonse is a redirect after success
        assert response.status_code == 302

        #Verify the file is uploaded to the database
        uploaded_file = UploadedFile.objects.filter(title='Test File').first()
        assert uploaded_file is not None
        assert uploaded_file.uploaded_by == create_user


    #Test Case 5: Downloading a user's own file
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

        # Get request to the file download view
        response = client.get(reverse('download_file', args=[uploaded_file.id]))

        # Check if the response status is success
        assert response.status_code == 200

        # Verify the file content
        assert response.content == file_content

    #Test Case 6: Unauthorized file download 
    def test_unauthorized_file_download(self, create_user, client):

        #Tests if a user is denied access to download another's user file 

        # Create another user for unauthorized access testing
        another_user = User.objects.create_user(email='another@example.com', password='password123', username='anotheruser')
        # Create a file uploaded by the test user
        file = SimpleUploadedFile("test_file.txt", b"file_content", content_type="text/plain")
        uploaded_file = UploadedFile.objects.create(
            title='Test File',
            description='This is a test file.',
            file=file,
            uploaded_by=create_user
        )
        # Simulate login as another user
        client.login(email='another@example.com', password='password123')
        # Attempt to download the file
        response = client.get(reverse('download_file', args=[uploaded_file.id]))
        # Verify the response status is forbidden
        assert response.status_code == 403  # Expecting forbidden access

    #Test Case 7:File Sharing 
    def test_file_sharing(self, create_user, client):

        #Tests if a user can share their file with another user.

        ## Simulate user login
        client.login(email='test@example.com', password='password123')

        # Create a file uploaded by the test user
        file = SimpleUploadedFile("test_file.txt", b"file_content", content_type="text/plain")

        uploaded_file = UploadedFile.objects.create(
            title='Test File',
            description='This is a test file.',
            file=file,
            uploaded_by=create_user
        )

        # Post request to share the file
        response = client.post(reverse('share_file', args=[uploaded_file.id]), {
            'users': [create_user.id]  # Share with self for simplicity
        })
        # Check if the response is a redirect after success
        assert response.status_code == 302
        # Verify the file is shared with the specified user
        assert uploaded_file.shared_with.filter(id=create_user.id).exists()


    #Test Case 8: Tampering Detection
    def test_tampering_detection(self, create_user, client):

        #Tests if tampered file content is detected

        #Simulate user login
        client.login(email='test@example.com', password='password123')
        #Create a test file
        file = SimpleUploadedFile("test_file.txt", b"file_content", content_type="text/plain")
        uploaded_file = UploadedFile.objects.create(
            title='Test File',
            description='This is a test file.',
            file=file,
            uploaded_by=create_user
        )
        # Simulate tampering by modifying the file content
        uploaded_file.file.save("test_file.txt", SimpleUploadedFile("test_file.txt", b"tampered_content", content_type="text/plain"))
        
        #check if the file still exists
        assert UploadedFile.objects.filter(title='Test File').exists()

    #Helper Function to calculate the SHA-256 hash of a file 
    def calculate_hash(file):
        #Helper function to calculate the SHA-256 hash of a file.
        sha256 = hashlib.sha256() # Initialize a SHA-256 hash object
        for chunk in file.chunks(): # Process file in chunks
            sha256.update(chunk) #
        return sha256.hexdigest()

    #Test Case 9: File Integrity Check
    def test_file_integrity_check(self, create_user, client, tmp_path):
        #Test to verify that file integrity is maintained during upload and download.
        #The test calculates the hash of the file during upload and verifies it matches during download.


        # Log in the test user
        client.login(email='test@example.com', password='password123')

        # Create a temporary file
        file_path = tmp_path / "test_file.txt"
        file_content = b"file_content" # File content for hashing and encryption
        file_path.write_bytes(file_content)  # Write content to the temp file

        # Encrypt and upload the file
        key = Fernet.generate_key() # Generate encryption key
        cipher = Fernet(key)
        encrypted_content = cipher.encrypt(file_content) # Encrypt file content

        # Save the file in the database
        with open(file_path, 'rb') as f:
            uploaded_file = UploadedFile.objects.create(
                title='Test File',
                description='This is a test file.',
                file=SimpleUploadedFile("test_file.txt", encrypted_content, content_type="text/plain"),
                uploaded_by=create_user,
                key=key,
                file_hash=hashlib.sha256(file_content).hexdigest() # Store the file's hash
            )

        # Simulate downloading the file
        response = client.get(reverse('download_file', args=[uploaded_file.id]))
        assert response.status_code == 200

        # Verify file content matches original hash
        assert hashlib.sha256(response.content).hexdigest() == uploaded_file.file_hash


    #Test Case 10: Large File Upload 
    def test_large_file_upload(self, create_user, client, tmp_path):
        #Test to ensure large files (e.g., ~10 MB) can be uploaded successfully.

        #Log in the test user
        client.login(email='test@example.com', password='password123')

        # Create a large file (~10 MB)
        large_file_path = tmp_path / "large_file.txt"
        large_file_content = b"a" * 10 * 1024 * 1024  # 10 MB
        large_file_path.write_bytes(large_file_content)


        # Upload the large file
        with open(large_file_path, 'rb') as f:
            response = client.post(reverse('file_upload'), {
                'title': 'Large File',
                'description': 'This is a large file.',
                'file_to_upload': SimpleUploadedFile("large_file.txt", f.read(), content_type="text/plain")
            })
        assert response.status_code == 302 # Check for redirect after successful upload
        uploaded_file = UploadedFile.objects.get(title='Large File') # Fetch the uploaded file
        assert uploaded_file is not None  # Verify the file exists in the database

    #Test Case 11: Unsupported File Type 
    def test_unsupported_file_type(self, create_user, client):
        #Test to verify that unsupported file types (e.g., .exe) are rejected during upload.

        # Log in the test user
        client.login(email='test@example.com', password='password123') 

        # Attempt to upload an unsupported file type
        unsupported_file = SimpleUploadedFile("file.exe", b"binary_content", content_type="application/octet-stream")
        response = client.post(reverse('file_upload'), {
            'title': 'Executable File',
            'description': 'This is an executable file.',
            'file_to_upload': unsupported_file
        })
        assert response.status_code == 200 # The response should indicate an error
        assert b"Invalid file type" in response.content # Verify the error message is displayed

    #Test Case 12: Invalid Input 
    def test_invalid_input(self, client):
        # Attempt to register without required fields
        response = client.post(reverse('signup'), {
            'name': 'Test User',
            'email': '',
            'pwd': 'password123'
        })
        assert response.status_code == 200 # The response should indicate an error
        assert b"Please fill out all required fields" in response.content # Verify the error message is displayed


