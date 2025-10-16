
from django.urls import path
from . import views

urlpatterns = [
    # VULNERABILITY: No authentication required for sensitive endpoints
    path('', views.index, name='index'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # VULNERABILITY: IDOR - Direct access to user profiles by ID
    path('profile/<int:user_id>/', views.user_profile, name='user_profile'),
    
    # VULNERABILITY: No authentication required for search
    path('search/', views.search_users, name='search_users'),
    
    # VULNERABILITY: IDOR - Direct access to posts by ID
    path('post/<int:post_id>/', views.post_detail, name='post_detail'),
    path('post/<int:post_id>/comment/', views.add_comment, name='add_comment'),
    path('create-post/', views.create_post, name='create_post'),
    
    # VULNERABILITY: No authentication required for file operations
    path('upload/', views.file_upload, name='file_upload'),
    path('xml-processor/', views.xml_processor, name='xml_processor'),
    
    # VULNERABILITY: IDOR - Direct access to admin logs
    path('admin-logs/', views.admin_logs, name='admin_logs'),
    
    # VULNERABILITY: IDOR - Direct access to secret data
    path('secrets/', views.secret_data, name='secret_data'),
    
    # VULNERABILITY: Extremely dangerous - raw SQL execution
    path('raw-sql/', views.raw_sql, name='raw_sql'),
]
