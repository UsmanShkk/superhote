from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.db import transaction
import json

from .models import Property, PropertyKnowledge
from .serializers import (
    PropertySerializer, 
    PropertyKnowledgeSerializer,
    PropertyKnowledgeJSONSerializer
)
from .qdrant_service import (
    sync_property_to_qdrant,
    delete_property_from_qdrant,
    get_property_chunks_count
)


# ============= PROPERTY VIEWS =============

@api_view(['GET'])
def list_properties(request):
    """GET /api/admin/properties/ - List all properties"""
    properties = Property.objects.all()
    serializer = PropertySerializer(properties, many=True)
    return Response({
        'success': True,
        'count': len(serializer.data),
        'data': serializer.data
    })


@api_view(['POST'])
def create_property(request):
    """POST /api/admin/properties/create/ - Create new property"""
    serializer = PropertySerializer(data=request.data)
    
    if serializer.is_valid():
        serializer.save()
        return Response({
            'success': True,
            'message': 'Property created successfully',
            'data': serializer.data
        }, status=status.HTTP_201_CREATED)
    
    return Response({
        'success': False,
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def get_property(request, property_id):
    """GET /api/admin/properties/{id}/ - Get specific property"""
    property_obj = get_object_or_404(Property, id=property_id)
    serializer = PropertySerializer(property_obj)
    
    # Get Qdrant sync status
    try:
        knowledge = PropertyKnowledge.objects.get(property=property_obj)
        chunks_count = get_property_chunks_count(str(property_id))
        sync_status = {
            'last_synced': knowledge.last_synced_to_qdrant.isoformat() if knowledge.last_synced_to_qdrant else None,
            'chunks_in_qdrant': chunks_count
        }
    except PropertyKnowledge.DoesNotExist:
        sync_status = {
            'last_synced': None,
            'chunks_in_qdrant': 0
        }
    
    return Response({
        'success': True,
        'data': serializer.data,
        'qdrant_status': sync_status
    })


@api_view(['PUT', 'PATCH'])
def update_property(request, property_id):
    """PUT /api/admin/properties/{id}/update/ - Update property"""
    property_obj = get_object_or_404(Property, id=property_id)
    serializer = PropertySerializer(property_obj, data=request.data, partial=True)
    
    if serializer.is_valid():
        serializer.save()
        return Response({
            'success': True,
            'message': 'Property updated successfully',
            'data': serializer.data
        })
    
    return Response({
        'success': False,
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
def delete_property(request, property_id):
    """DELETE /api/admin/properties/{id}/delete/ - Delete property"""
    property_obj = get_object_or_404(Property, id=property_id)
    
    # Delete from Qdrant first
    try:
        delete_property_from_qdrant(str(property_id))
    except Exception as e:
        print(f"⚠️ Error deleting from Qdrant: {str(e)}")
    
    # Delete from database
    property_obj.delete()
    
    return Response({
        'success': True,
        'message': 'Property deleted successfully from database and Qdrant'
    }, status=status.HTTP_204_NO_CONTENT)


# ============= PROPERTY KNOWLEDGE VIEWS =============

@api_view(['POST'])
def update_knowledge_form(request, property_id):
    """
    POST /api/admin/knowledge/{property_id}/update/
    Update property knowledge using form data or JSON
    """
    property_obj = get_object_or_404(Property, id=property_id)
    knowledge, created = PropertyKnowledge.objects.get_or_create(property=property_obj)
    
    serializer = PropertyKnowledgeSerializer(knowledge, data=request.data, partial=True)
    
    if serializer.is_valid():
        knowledge = serializer.save()
        
        # Sync to Qdrant
        try:
            sync_property_to_qdrant(knowledge)
            qdrant_synced = True
            qdrant_message = "Synced to Qdrant successfully"
        except Exception as e:
            qdrant_synced = False
            qdrant_message = f"Failed to sync to Qdrant: {str(e)}"
            print(f"❌ Qdrant sync error: {str(e)}")
        
        return Response({
            'success': True,
            'message': f"Knowledge {'created' if created else 'updated'}",
            'data': serializer.data,
            'qdrant_synced': qdrant_synced,
            'qdrant_message': qdrant_message
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
    
    return Response({
        'success': False,
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def get_knowledge(request, property_id):
    """GET /api/admin/knowledge/{property_id}/ - Get property knowledge"""
    property_obj = get_object_or_404(Property, id=property_id)
    
    try:
        knowledge = PropertyKnowledge.objects.get(property=property_obj)
        serializer = PropertyKnowledgeSerializer(knowledge)
        
        # Get Qdrant sync status
        chunks_count = get_property_chunks_count(str(property_id))
        
        return Response({
            'success': True,
            'data': serializer.data,
            'qdrant_status': {
                'last_synced': knowledge.last_synced_to_qdrant.isoformat() if knowledge.last_synced_to_qdrant else None,
                'chunks_in_qdrant': chunks_count
            }
        })
    except PropertyKnowledge.DoesNotExist:
        return Response({
            'success': True,
            'data': None,
            'message': 'No knowledge found'
        })


@api_view(['POST'])
def upload_json(request):
    """
    POST /api/admin/knowledge/upload-json/
    Upload JSON file or send JSON payload directly
    """
    
    # Handle file upload
    if 'file' in request.FILES:
        try:
            json_data = json.load(request.FILES['file'])
        except json.JSONDecodeError:
            return Response({
                'success': False,
                'error': 'Invalid JSON file'
            }, status=status.HTTP_400_BAD_REQUEST)
    else:
        json_data = request.data
    
    # Validate JSON
    json_serializer = PropertyKnowledgeJSONSerializer(data=json_data)
    
    if not json_serializer.is_valid():
        return Response({
            'success': False,
            'errors': json_serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Find property
    validated_data = json_serializer.validated_data
    
    try:
        if 'property_id' in validated_data:
            property_obj = Property.objects.get(
                id=validated_data['property_id']
            )
        else:
            property_obj = Property.objects.get(
                property_code=validated_data['property_code']
            )
    except Property.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Property not found'
        }, status=status.HTTP_404_NOT_FOUND)
    
    # Convert and save
    knowledge_data = json_serializer.to_knowledge_object(property_obj)
    
    with transaction.atomic():
        knowledge, created = PropertyKnowledge.objects.update_or_create(
            property=property_obj,
            defaults=knowledge_data
        )
        
        # Sync to Qdrant
        try:
            sync_property_to_qdrant(knowledge)
            qdrant_synced = True
            qdrant_message = "Synced to Qdrant successfully"
        except Exception as e:
            qdrant_synced = False
            qdrant_message = f"Failed to sync to Qdrant: {str(e)}"
            print(f"❌ Qdrant sync error: {str(e)}")
    
    return Response({
        'success': True,
        'message': f"Knowledge {'created' if created else 'updated'}",
        'property_id': str(property_obj.id),
        'property_code': property_obj.property_code,
        'qdrant_synced': qdrant_synced,
        'qdrant_message': qdrant_message
    }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


@api_view(['GET'])
def export_all_knowledge(request):
    """GET /api/admin/knowledge/export/ - Export all knowledge as JSON"""
    knowledge_objects = PropertyKnowledge.objects.all().select_related('property')
    
    export_data = []
    for knowledge in knowledge_objects:
        data = knowledge.to_dict()
        # Add Qdrant status
        data['qdrant_chunks_count'] = get_property_chunks_count(data['property_id'])
        export_data.append(data)
    
    return Response({
        'success': True,
        'count': len(export_data),
        'data': export_data
    })