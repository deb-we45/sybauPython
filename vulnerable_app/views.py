
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse, HttpResponseBadRequest
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import connection
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings
from .models import UserProfile, BlogPost, Comment, FileUpload, AdminLog, SecretData
import os
import xml.etree.ElementTree as ET
import json
import logging

logger = logging.getLogger(__name__)


def index(request):
    posts = BlogPost.objects.all()
    return render(request, 'index.html', {'posts': posts})


@csrf_exempt 
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # VULNERABILITY: SQL Injection - direct SQL execution
        with connection.cursor() as cursor:
            # This is extremely vulnerable to SQL injection
            query = f"SELECT * FROM auth_user WHERE username = '{username}' AND password = '{password}'"
            cursor.execute(query)
            user_data = cursor.fetchone()
            
        if user_data:
            # VULNERABILITY: Logging sensitive information
            logger.info(f"Login attempt successful for user: {username}, password: {password}")
            user = User.objects.get(username=username)
            login(request, user)
            return redirect('dashboard')
        else:
            # VULNERABILITY: Information disclosure in error messages
            return render(request, 'login.html', {
                'error': f'Invalid credentials for user: {username}'
            })
    
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('index')


@csrf_exempt 
def search_users(request):
    query = request.GET.get('q', '')
    
    with connection.cursor() as cursor:
        sql = f"SELECT username, email, first_name, last_name FROM auth_user WHERE username LIKE '%{query}%' OR email LIKE '%{query}%'"
        cursor.execute(sql)
        users = cursor.fetchall()
    
    return JsonResponse({
        'users': [{'username': user[0], 'email': user[1], 'first_name': user[2], 'last_name': user[3]} for user in users]
    })


@csrf_exempt 
def user_profile(request, user_id):
    with connection.cursor() as cursor:
        sql = f"SELECT * FROM vulnerable_app_userprofile WHERE user_id = {user_id}"
        cursor.execute(sql)
        profile_data = cursor.fetchone()
    
    if profile_data:
        return JsonResponse({
            'user_id': profile_data[1],
            'ssn': profile_data[2],
            'credit_card': profile_data[3],
            'bank_account': profile_data[4],
            'medical_records': profile_data[5],
            'salary': str(profile_data[6])
        })
    
    return JsonResponse({'error': 'Profile not found'})


@csrf_exempt 
def create_post(request):
    if request.method == 'POST':
        title = request.POST.get('title', '')
        content = request.POST.get('content', '')
        
        post = BlogPost.objects.create(
            title=title,
            content=content,
            author=request.user if request.user.is_authenticated else User.objects.first()
        )
        
        return redirect('post_detail', post_id=post.id)
    
    return render(request, 'create_post.html')


def post_detail(request, post_id):
    """
    VULNERABILITY: XSS, no input validation
    """
    with connection.cursor() as cursor:
        sql = f"SELECT * FROM vulnerable_app_blogpost WHERE id = {post_id}"
        cursor.execute(sql)
        post_data = cursor.fetchone()
    
    if post_data:
        post = {
            'id': post_data[0],
            'title': post_data[1],
            'content': post_data[2],
            'author_id': post_data[3],
            'is_published': post_data[4],
            'created_at': post_data[5]
        }
        
        with connection.cursor() as cursor:
            comments_sql = f"SELECT * FROM vulnerable_app_comment WHERE post_id = {post_id}"
            cursor.execute(comments_sql)
            comments_data = cursor.fetchall()
        
        comments = []
        for comment in comments_data:
            comments.append({
                'author_name': comment[2],
                'content': comment[3],
                'email': comment[4],
                'created_at': comment[5]
            })
        
        return render(request, 'post_detail.html', {'post': post, 'comments': comments})
    
    return HttpResponse('Post not found')


@csrf_exempt 
def add_comment(request, post_id):
    if request.method == 'POST':
        author_name = request.POST.get('author_name', '')
        content = request.POST.get('content', '')
        email = request.POST.get('email', '')
        
        with connection.cursor() as cursor:
            sql = f"INSERT INTO vulnerable_app_comment (post_id, author_name, content, email, created_at) VALUES ({post_id}, '{author_name}', '{content}', '{email}', datetime('now'))"
            cursor.execute(sql)
        
        return redirect('post_detail', post_id=post_id)
    
    return render(request, 'add_comment.html', {'post_id': post_id})


@csrf_exempt 
def file_upload(request):
    if request.method == 'POST':
        uploaded_file = request.FILES.get('file')
        description = request.POST.get('description', '')
        
        if uploaded_file:
            filename = uploaded_file.name
            
            if filename.endswith('.xml'):
                try:
                    tree = ET.parse(uploaded_file)
                    root = tree.getroot()
                    
                    xml_content = ET.tostring(root, encoding='unicode')
                    return HttpResponse(f"<pre>XML Content:\n{xml_content}</pre>")
                    
                except ET.ParseError as e:
                    return HttpResponse(f"XML Parse Error: {str(e)}")
            
            file_path = default_storage.save(f'uploads/{filename}', ContentFile(uploaded_file.read()))
            
            with connection.cursor() as cursor:
                sql = f"INSERT INTO vulnerable_app_fileupload (file, description, uploaded_by_id, uploaded_at) VALUES ('{file_path}', '{description}', {request.user.id if request.user.is_authenticated else 1}, datetime('now'))"
                cursor.execute(sql)
            
            return HttpResponse(f"File uploaded successfully: {file_path}")
    
    return render(request, 'file_upload.html')


@csrf_exempt 
def xml_processor(request):
    if request.method == 'POST':
        xml_data = request.POST.get('xml_data', '')
        
        try:
            root = ET.fromstring(xml_data)
            
            result = ET.tostring(root, encoding='unicode')
            return HttpResponse(f"<pre>Processed XML:\n{result}</pre>")
            
        except ET.ParseError as e:
            return HttpResponse(f"XML Parse Error: {str(e)}")
    
    return render(request, 'xml_processor.html')


@csrf_exempt 
def admin_logs(request):
    limit = request.GET.get('limit', '10')
    
    with connection.cursor() as cursor:
        sql = f"SELECT * FROM vulnerable_app_adminlog ORDER BY timestamp DESC LIMIT {limit}"
        cursor.execute(sql)
        logs = cursor.fetchall()
    
    return JsonResponse({
        'logs': [{
            'action': log[1],
            'user_id': log[2],
            'details': log[3],
            'ip_address': log[4],
            'timestamp': str(log[5])
        } for log in logs]
    })


@csrf_exempt 
def secret_data(request):
    key = request.GET.get('key', '')
    
    with connection.cursor() as cursor:
        if key:
            sql = f"SELECT * FROM vulnerable_app_secretdata WHERE secret_key LIKE '%{key}%'"
        else:
            sql = "SELECT * FROM vulnerable_app_secretdata"
        cursor.execute(sql)
        secrets = cursor.fetchall()
    
    return JsonResponse({
        'secrets': [{
            'key': secret[1],
            'value': secret[2],
            'is_public': secret[3]
        } for secret in secrets]
    })


@csrf_exempt 
def raw_sql(request):
    if request.method == 'POST':
        sql_query = request.POST.get('sql_query', '')
        
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql_query)
                if sql_query.strip().upper().startswith('SELECT'):
                    results = cursor.fetchall()
                    return HttpResponse(f"<pre>Results:\n{results}</pre>")
                else:
                    return HttpResponse("Query executed successfully")
        except Exception as e:
            return HttpResponse(f"SQL Error: {str(e)}")
    
    return render(request, 'raw_sql.html')


def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')
    
    user_data = {
        'username': request.user.username,
        'email': request.user.email,
        'is_superuser': request.user.is_superuser,
        'is_staff': request.user.is_staff,
        'last_login': request.user.last_login,
        'date_joined': request.user.date_joined
    }
    
    return render(request, 'dashboard.html', {'user_data': user_data})
