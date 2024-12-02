# File Name: models.py
# Group Number: 10
# Group Members Names : Soham Desai, Cody Cartwright
# Group Members Seneca Email : ccartwright4@myseneca.ca, sdesai43@myseneca.ca
# Date : 11/20/2024
# Authenticity Declaration :
# I declare this submission is the result of our group work and has not been
# shared with any other groups/students or 3rd party content provider. This submitted
# piece of work is entirely of my own creation.

from django.contrib.auth.models import AbstractUser 
from django.db import models
from django.contrib.auth import get_user_model
from django.conf import settings
from django.contrib.auth.base_user import BaseUserManager
import hashlib

#Customer manager for the CustomUser Model
# class CustomUserManager(BaseUserManager):
#     #Method to create a regular user
#     def create_user(self, email, password=None, **extra_fields):
#         #Ensure that email is provided
#         if not email:
#             raise ValueError('The Email field must be set')
#         #Normalize the email to lowercase
#         email = self.normalize_email(email)
#         #Create a user instance with the provided email and extra fields
#         user = self.model(email=email, **extra_fields)
#         #Set the password for the user
#         user.set_password(password)

#         #Save the user instance to the database
#         user.save(using=self._db)
#         return user

#     #Method to create superuser
#     def create_superuser(self, email, password=None, **extra_fields):
#         #Set default values for superuser fields
#         extra_fields.setdefault('is_staff', True)
#         extra_fields.setdefault('is_superuser', True)
#         extra_fields.setdefault('is_active', True)


#         #Ensure the superuser has the correct flags set
#         if extra_fields.get('is_staff') is not True:
#             raise ValueError('Superuser must have is_staff=True.')
#         if extra_fields.get('is_superuser') is not True:
#             raise ValueError('Superuser must have is_superuser=True.')

#         #Set the username to the local part of the email (before @)
#         username = email.split('@')[0]
#         extra_fields.setdefault('username', username)
        
#         #create the superuser by calling the create_user method
#         return self.create_user(email, password, **extra_fields)



class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        
        # Set default username if not provided
        extra_fields.setdefault('username', email.split('@')[0])

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if not extra_fields.get('is_staff'):
            raise ValueError('Superuser must have is_staff=True.')
        if not extra_fields.get('is_superuser'):
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)





#Custom user model that extends AbstractUser
class CustomUser (AbstractUser ):
    email = models.EmailField(unique=True) #Email is the unique identifer 
    username = models.CharField(max_length=150, unique=True, null=True, blank=True) #Username is optional 
    name = models.CharField(max_length=255, blank=True, null=True) #Full name of the user

    #Specify that the username field is not the unique identifer
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self):
        #Return the email for string representation of the user  
        return self.email
#Model to represent uploaded files 
class UploadedFile(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    file = models.FileField(upload_to='uploads/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    key = models.BinaryField()
    shared_with = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='shared_files', blank=True)
    file_hash = models.CharField(max_length=64, blank=True, null=True)  # SHA-256 hash field

    def save(self, *args, **kwargs):
        if self.file and not self.file_hash:
            # Calculate SHA-256 hash
            self.file.seek(0)  # Ensure the file pointer is at the beginning
            sha256 = hashlib.sha256()
            for chunk in self.file.chunks():
                sha256.update(chunk)
            self.file_hash = sha256.hexdigest()
            self.file.seek(0)  # Reset the file pointer after hashing
        super().save(*args, **kwargs)

