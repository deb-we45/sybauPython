"""
URL configuration for vulnerable_django project.

WARNING: This URL configuration contains intentional security vulnerabilities
for educational purposes only. DO NOT use in production!

Vulnerabilities included:
- No CSRF protection
- Exposed admin interface
- Insecure file serving
- No authentication requirements
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve
from django.http import HttpResponse
import os

# VULNERABILITY: Exposed admin interface without proper protection
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('vulnerable_app.urls')),
]

# VULNERABILITY: Insecure static file serving in production
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
    
    # VULNERABILITY: Exposing sensitive files
    urlpatterns += [
        path('debug/settings/', lambda request: HttpResponse(
            f"<pre>{settings.__dict__}</pre>", 
            content_type='text/html'
        )),
        path('debug/secret/', lambda request: HttpResponse(
            f"<pre>SECRET_KEY: {settings.SECRET_KEY}</pre>", 
            content_type='text/html'
        )),
    ]
