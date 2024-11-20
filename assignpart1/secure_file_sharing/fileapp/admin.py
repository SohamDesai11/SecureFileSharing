
#import the necessary modules from django
from django.contrib import admin
from .models import CustomUser, UploadedFile 

# Register your models here
#we are importing the uploaded file model for registration
from django.contrib import admin
from .models import UploadedFile

#import user admin to customize the admin interface for customuser model
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, UploadedFile

#Customizing the admin interface for the custom user model
class CustomUserAdmin(UserAdmin):
    model = CustomUser # The model being customized is CustomUser

    #Fields to display in the user list view
    list_display = ('email', 'username', 'name', 'is_staff', 'is_active',)

    #Fileds to filter the user list view by 
    list_filter = ('email', 'is_staff', 'is_active',)
    #Fieldset define the layout fields in the user edit form
    fieldsets = (
        (None, {'fields': ('email', 'password')}), # Basic authentication fields
        ('Personal info', {'fields': ('name',)}), # Additional personal info field
        ('Permissions', {'fields': ('is_staff', 'is_active', 'groups', 'user_permissions')}),
        # Permissions section
    )

    # Fieldsets to display when adding a new user (with password fields)
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'name', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )

    # Fields to search by in the admin interface
    search_fields = ('email',)
    # Default ordering of users in the list view
    ordering = ('email',)

# Customizing the admin interface for the UploadedFile model
class UploadedFileAdmin(admin.ModelAdmin):
    # Fields to display in the uploaded file list view
    list_display = ('title', 'description', 'uploaded_at', 'uploaded_by')

    # Fields to filter the uploaded files list view by
    list_filter = ('uploaded_at', 'uploaded_by')

    # Fields to search by in the uploaded files list view
    search_fields = ('title', 'description')

    # Fields to mark as read-only (cannot be edited) in the uploaded file detail view
    readonly_fields = ('uploaded_at',)

# Register the CustomUser model with the customized admin interface
admin.site.register(CustomUser, CustomUserAdmin)

# Register the UploadedFile model with the customized admin interface
admin.site.register(UploadedFile, UploadedFileAdmin)