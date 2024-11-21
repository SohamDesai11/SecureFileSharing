# Introduction  
The Secure File Sharing Application allows users to upload, encrypt, download and share files with other users. It includes features such as secure user authentication, encrypted file storage.


# Features

1) User Registration & Login
- User can sign up with their email, name and password
- Login is secured with password hashing 

2) File Upload and Encryption
- Users can upload files that are encrypted using the Cryptography libraries
- Some supported file types: .jpg, jpeg, .png, .gifs

3) Secure Filing Sharing 
- Files can be shared with other registered users
- Shared users can download the file securely after decryption

4) File Management 
- Users can view their uploaded and shared files in their dashboard


# Setup
Before setting up the application, ensure that you have the following things installed in your codespace.

1) Python 3.8+
If you don't know if you have python downloaded copy this code and paste onto the terminal: 
python --version

- If You don't have python downloaded copy this code and paste onto the terminal:
pip install python

2) Django 4.0 +
- To check if Django is already installed copy this code and paste onto the terminal 
python -m django --version

- To download Django copy this code and paste onto the terminal:
pip install Django

3) Cryptography
-To Download python cryptography library simply copy this and paste onto the terminal:
pip install cryptography


4) Configure the database
- To run migrations to set up the database schema copy this and paste onto the terminal:
python manage.py makemigrations
python manage.py migrate

5) Create a Superuser
To access the admin panel, create a superuser
python manage.py createsuperuser

6)Run the server
- To start the Django development server:
python manage.py runserver


# Testing
Manual Testing
- Signup / Login
    - Register with a name, email & password
    - Log in with the same credentials
- File Upload
    - Navigate to the file upload page, fill in the details, and upload a supported type file
    - Ensure the file is listed under "Upload File Page".
- File Sharing 
    -  Share a file with another user and verify that it appears in their shared file section of the webpage. 
- File download
    - Download an encrypted file, ensure the file decrypts properly and is accessible

# Troubleshooting
1) Migration Issues:
    - If Migration fail, delete the migration folder in each app and try recreating them. Using this line of code.
            python manage.py makemigrations
            python manage.py migrate

2) File Upload Issues
- Issue: "Invalid File Type"
- Solution:
- Verify the file type. Only PNG, JPG, JPEG, and GIF files are allowed by default
- Check that the /uploads directory exists
3) User Authentication Issues
- Issue: Unable to log in after creating a new ccount
- Solution: 
- Ensure that the password meets the required password you created during the sign up
- Confirm that the user account is active and has correct credentials 

4) Email Already Exists
- Issue: "Email already exists" error during sign-up
- Solution:
- Use a Unique email address for each account
