"""
urls_root.py — URL root project SIKMA WebGIS.
Mendelegasikan ke urls.py milik app sikma.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('sikma.urls')),
]
