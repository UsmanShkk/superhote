"""
URL configuration for airbnb_chatbot project.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/admin/', include('admin_data.urls')),
    path('api/chatbot/', include('admin_data.chatbot_urls')),
]

