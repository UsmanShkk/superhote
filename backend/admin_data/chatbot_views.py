# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from rest_framework import status
# from django.shortcuts import get_object_or_404

# from .models import Property
# from .qdrant_service import search_property_knowledge, generate_answer


# @api_view(['POST'])
# def chatbot_query(request):
#     """
#     Chatbot endpoint - Guest asks questions about a property
    
#     POST /api/chatbot/query/
    
#     Body:
#     {
#         "property_id": "uuid",
#         "message": "What's the WiFi password?"
#     }
#     """
    
#     # Get data from request
#     property_id = request.data.get('property_id')
#     user_message = request.data.get('message')
    
#     # Validation
#     if not property_id:
#         return Response({
#             'success': False,
#             'error': 'property_id is required'
#         }, status=status.HTTP_400_BAD_REQUEST)
    
#     if not user_message:
#         return Response({
#             'success': False,
#             'error': 'message is required'
#         }, status=status.HTTP_400_BAD_REQUEST)
    
#     # Verify property exists
#     try:
#         property_obj = Property.objects.get(id=property_id, is_active=True)
#     except Property.DoesNotExist:
#         return Response({
#             'success': False,
#             'error': 'Property not found'
#         }, status=status.HTTP_404_NOT_FOUND)
    
#     try:
#         # Step 1: Search Qdrant for relevant context
#         context_docs = search_property_knowledge(
#             query=user_message,
#             property_id=property_id,
#             k=3
#         )
        
#         # Step 2: Generate answer using LLM
#         answer = generate_answer(
#             query=user_message,
#             context_docs=context_docs,
#             property_name=property_obj.name
#         )
        
#         return Response({
#             'success': True,
#             'property_name': property_obj.name,
#             'question': user_message,
#             'answer': answer,
#             'sources_count': len(context_docs)
#         })
        
#     except Exception as e:
#         print(f"❌ Chatbot error: {str(e)}")
#         return Response({
#             'success': False,
#             'error': 'An error occurred while processing your question. Please try again.'
#         }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# @api_view(['GET'])
# def list_active_properties(request):
#     """
#     List all active properties for property selection
    
#     GET /api/chatbot/properties/
#     """
#     properties = Property.objects.filter(is_active=True)
    
#     data = [
#         {
#             'id': str(prop.id),
#             'name': prop.name,
#             'property_code': prop.property_code
#         }
#         for prop in properties
#     ]
    
#     return Response({
#         'success': True,
#         'count': len(data),
#         'properties': data
#     })
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from .models import Property
from .qdrant_service import search_property_knowledge, generate_answer


@api_view(['POST'])
def chatbot_query(request):
    """
    Chatbot endpoint - Guest asks questions about a property
    
    POST /api/chatbot/query/
    
    Body:
    {
        "property_id": "uuid",
        "message": "What's the WiFi password?"
    }
    """
    
    # Get data from request
    property_id = request.data.get('property_id')
    user_message = request.data.get('message')
    
    # Validation
    if not property_id:
        return Response({
            'success': False,
            'error': 'property_id is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    if not user_message:
        return Response({
            'success': False,
            'error': 'message is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Verify property exists
    try:
        property_obj = Property.objects.get(id=property_id, is_active=True)
    except Property.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Property not found'
        }, status=status.HTTP_404_NOT_FOUND)
    
    try:
        # Step 1: Search Qdrant for relevant context
        context_docs = search_property_knowledge(
            query=user_message,
            property_id=property_id,
            k=3
        )
        
        # Step 2: Check if we have enough context (escalation logic)
        needs_escalation = False
        escalation_reason = None
        
        if not context_docs or len(context_docs) == 0:
            needs_escalation = True
            escalation_reason = "no_information"
            answer = "I don't have information about that in my knowledge base."
        else:
            # Step 3: Generate answer using LLM
            answer = generate_answer(
                query=user_message,
                context_docs=context_docs,
                property_name=property_obj.name
            )
            
            # Check if LLM says it doesn't know
            uncertain_phrases = [
                "i don't have",
                "i'm not sure",
                "i don't know",
                "i cannot answer",
                "not enough information",
                "contact the property manager"
            ]
            
            if any(phrase in answer.lower() for phrase in uncertain_phrases):
                needs_escalation = True
                escalation_reason = "uncertain_answer"
        
        # Build response
        response_data = {
            'success': True,
            'property_name': property_obj.name,
            'question': user_message,
            'answer': answer,
            'sources_count': len(context_docs)
        }
        
        # Add escalation info if needed
        if needs_escalation:
            # Get emergency contacts from property knowledge
            try:
                from .models import PropertyKnowledge
                knowledge = PropertyKnowledge.objects.get(property=property_obj)
                
                escalation_options = {
                    'needs_escalation': True,
                    'reason': escalation_reason,
                    'message': "Would you like to contact the property manager for help with this?",
                }
                
                # Add contact methods if available
                if knowledge.emergency_contacts:
                    escalation_options['contacts'] = knowledge.emergency_contacts
                
                response_data['escalation'] = escalation_options
                
            except PropertyKnowledge.DoesNotExist:
                response_data['escalation'] = {
                    'needs_escalation': True,
                    'reason': escalation_reason,
                    'message': "I'm not sure about that. Please contact support for assistance."
                }
        
        return Response(response_data)
        
    except Exception as e:
        print(f"❌ Chatbot error: {str(e)}")
        return Response({
            'success': False,
            'error': 'An error occurred while processing your question. Please try again.'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def list_active_properties(request):
    """
    List all active properties for property selection
    
    GET /api/chatbot/properties/
    """
    properties = Property.objects.filter(is_active=True)
    
    data = [
        {
            'id': str(prop.id),
            'name': prop.name,
            'property_code': prop.property_code
        }
        for prop in properties
    ]
    
    return Response({
        'success': True,
        'count': len(data),
        'properties': data
    })