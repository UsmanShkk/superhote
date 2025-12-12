from django.urls import path
from . import views

urlpatterns = [
        # Property Management
        path('properties/', views.list_properties, name='list-properties'),
        path('properties/create/', views.create_property, name='create-property'),
        path('properties/<uuid:property_id>/', views.get_property, name='get-property'),
        path('properties/<uuid:property_id>/update/', views.update_property, name='update-property'),
        path('properties/<uuid:property_id>/delete/', views.delete_property, name='delete-property'),
        
        # Property Knowledge - Form Data
        path('knowledge/<uuid:property_id>/update/', views.update_knowledge_form, name='update-knowledge-form'),
        path('knowledge/<uuid:property_id>/', views.get_knowledge, name='get-knowledge'),
        
        # Property Knowledge - JSON Upload
        path('knowledge/upload-json/', views.upload_json, name='upload-json'),
        
        # Export
        path('knowledge/export/', views.export_all_knowledge, name='export-all'),
    ]
