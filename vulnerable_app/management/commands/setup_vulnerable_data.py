"""
Management command to set up vulnerable test data.

WARNING: This command creates intentionally vulnerable test data
for educational purposes only. DO NOT use in production!
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from vulnerable_app.models import UserProfile, BlogPost, Comment, SecretData, AdminLog
import os


class Command(BaseCommand):
    help = 'Set up vulnerable test data for educational purposes'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.WARNING(
                'WARNING: This command creates intentionally vulnerable test data!'
            )
        )
        
        # Create test users
        self.create_test_users()
        
        # Create test blog posts with XSS content
        self.create_test_posts()
        
        # Create test comments with XSS content
        self.create_test_comments()
        
        # Create test secret data
        self.create_test_secrets()
        
        # Create test admin logs
        self.create_test_logs()
        
        self.stdout.write(
            self.style.SUCCESS('Successfully created vulnerable test data!')
        )

    def create_test_users(self):
        """Create test users with vulnerable profiles"""
        users_data = [
            {
                'username': 'admin',
                'email': 'admin@vulnerable.com',
                'password': 'admin123',
                'is_superuser': True,
                'is_staff': True,
                'profile': {
                    'ssn': '123-45-6789',
                    'credit_card': '4111-1111-1111-1111',
                    'bank_account': '1234567890',
                    'medical_records': 'Patient has diabetes and high blood pressure',
                    'salary': 75000.00
                }
            },
            {
                'username': 'user1',
                'email': 'user1@vulnerable.com',
                'password': 'password',
                'profile': {
                    'ssn': '987-65-4321',
                    'credit_card': '5555-5555-5555-4444',
                    'bank_account': '0987654321',
                    'medical_records': 'Patient has allergies to penicillin',
                    'salary': 45000.00
                }
            },
            {
                'username': 'test',
                'email': 'test@vulnerable.com',
                'password': 'test123',
                'profile': {
                    'ssn': '111-22-3333',
                    'credit_card': '4000-0000-0000-0002',
                    'bank_account': '1122334455',
                    'medical_records': 'Patient has no known allergies',
                    'salary': 35000.00
                }
            }
        ]
        
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'email': user_data['email'],
                    'is_superuser': user_data.get('is_superuser', False),
                    'is_staff': user_data.get('is_staff', False)
                }
            )
            if created:
                user.set_password(user_data['password'])
                user.save()
                
                # Create vulnerable profile
                profile_data = user_data['profile']
                UserProfile.objects.create(
                    user=user,
                    ssn=profile_data['ssn'],
                    credit_card=profile_data['credit_card'],
                    bank_account=profile_data['bank_account'],
                    medical_records=profile_data['medical_records'],
                    salary=profile_data['salary']
                )
                
                self.stdout.write(f'Created user: {user.username}')

    def create_test_posts(self):
        """Create test blog posts with XSS content"""
        posts_data = [
            {
                'title': 'Welcome to Vulnerable Django',
                'content': 'This is a test post with <script>alert("XSS")</script> vulnerability.',
                'author_username': 'admin'
            },
            {
                'title': 'Security Testing',
                'content': 'This post contains <img src=x onerror=alert("XSS")> for testing.',
                'author_username': 'user1'
            },
            {
                'title': 'Template Injection Test',
                'content': 'Try this: {{7*7}} or {{config}} for template injection.',
                'author_username': 'test'
            }
        ]
        
        for post_data in posts_data:
            try:
                author = User.objects.get(username=post_data['author_username'])
                post, created = BlogPost.objects.get_or_create(
                    title=post_data['title'],
                    defaults={
                        'content': post_data['content'],
                        'author': author
                    }
                )
                if created:
                    self.stdout.write(f'Created post: {post.title}')
            except User.DoesNotExist:
                self.stdout.write(f'User {post_data["author_username"]} not found')

    def create_test_comments(self):
        """Create test comments with XSS content"""
        comments_data = [
            {
                'post_title': 'Welcome to Vulnerable Django',
                'author_name': '<script>alert("XSS")</script>',
                'content': 'This comment has <img src=x onerror=alert("XSS")> vulnerability.',
                'email': 'hacker@evil.com'
            },
            {
                'post_title': 'Security Testing',
                'author_name': 'Test User',
                'content': 'Try this: <svg onload=alert("XSS")></svg>',
                'email': 'test@example.com'
            }
        ]
        
        for comment_data in comments_data:
            try:
                post = BlogPost.objects.get(title=comment_data['post_title'])
                comment, created = Comment.objects.get_or_create(
                    post=post,
                    author_name=comment_data['author_name'],
                    defaults={
                        'content': comment_data['content'],
                        'email': comment_data['email']
                    }
                )
                if created:
                    self.stdout.write(f'Created comment on: {post.title}')
            except BlogPost.DoesNotExist:
                self.stdout.write(f'Post {comment_data["post_title"]} not found')

    def create_test_secrets(self):
        """Create test secret data"""
        secrets_data = [
            {
                'secret_key': 'database_password',
                'secret_value': 'super_secret_db_password_123',
                'is_public': False
            },
            {
                'secret_key': 'api_key',
                'secret_value': 'sk-1234567890abcdef',
                'is_public': False
            },
            {
                'secret_key': 'admin_token',
                'secret_value': 'admin_token_xyz789',
                'is_public': False
            },
            {
                'secret_key': 'public_info',
                'secret_value': 'This is public information',
                'is_public': True
            }
        ]
        
        for secret_data in secrets_data:
            secret, created = SecretData.objects.get_or_create(
                secret_key=secret_data['secret_key'],
                defaults={
                    'secret_value': secret_data['secret_value'],
                    'is_public': secret_data['is_public']
                }
            )
            if created:
                self.stdout.write(f'Created secret: {secret.secret_key}')

    def create_test_logs(self):
        """Create test admin logs"""
        logs_data = [
            {
                'action': 'User login',
                'user_username': 'admin',
                'details': 'User logged in from IP 192.168.1.100',
                'ip_address': '192.168.1.100'
            },
            {
                'action': 'File upload',
                'user_username': 'user1',
                'details': 'Uploaded file: malicious.php',
                'ip_address': '192.168.1.101'
            },
            {
                'action': 'Database query',
                'user_username': 'test',
                'details': 'Executed: SELECT * FROM auth_user',
                'ip_address': '192.168.1.102'
            }
        ]
        
        for log_data in logs_data:
            try:
                user = User.objects.get(username=log_data['user_username'])
                log, created = AdminLog.objects.get_or_create(
                    action=log_data['action'],
                    user=user,
                    defaults={
                        'details': log_data['details'],
                        'ip_address': log_data['ip_address']
                    }
                )
                if created:
                    self.stdout.write(f'Created log: {log.action}')
            except User.DoesNotExist:
                self.stdout.write(f'User {log_data["user_username"]} not found')
