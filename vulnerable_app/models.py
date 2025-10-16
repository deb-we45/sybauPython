
from django.db import models
from django.contrib.auth.models import User
import json


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # VULNERABILITY: Storing sensitive data in plain text
    ssn = models.CharField(max_length=11, blank=True)  # Social Security Number
    credit_card = models.CharField(max_length=19, blank=True)
    bank_account = models.CharField(max_length=20, blank=True)
    # VULNERABILITY: No encryption for sensitive data
    medical_records = models.TextField(blank=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username}'s profile"


class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    # VULNERABILITY: No HTML sanitization
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    # VULNERABILITY: No access control
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title


class Comment(models.Model):
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE)
    # VULNERABILITY: No input validation or sanitization
    author_name = models.CharField(max_length=100)
    # VULNERABILITY: XSS vulnerability - no HTML escaping
    content = models.TextField()
    # VULNERABILITY: No email validation
    email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Comment by {self.author_name} on {self.post.title}"


class FileUpload(models.Model):
    # VULNERABILITY: No file type restrictions
    file = models.FileField(upload_to='uploads/')
    # VULNERABILITY: No input validation
    description = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.file.name} uploaded by {self.uploaded_by.username}"


class AdminLog(models.Model):
    # VULNERABILITY: Logging sensitive information
    action = models.CharField(max_length=200)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    # VULNERABILITY: Storing sensitive data in logs
    details = models.TextField()
    ip_address = models.GenericIPAddressField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.action} by {self.user.username} at {self.timestamp}"


class SecretData(models.Model):
    # VULNERABILITY: Storing secrets in plain text
    secret_key = models.CharField(max_length=100)
    secret_value = models.TextField()
    # VULNERABILITY: No access control
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Secret: {self.secret_key}"
