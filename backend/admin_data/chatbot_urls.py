from django.urls import path
from . import chatbot_views

urlpatterns = [
    # Chatbot endpoints
    path('query/', chatbot_views.chatbot_query, name='chatbot-query'),
    path('properties/', chatbot_views.list_active_properties, name='chatbot-properties'),
]

