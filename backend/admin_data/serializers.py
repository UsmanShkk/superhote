from rest_framework import serializers
from .models import Property, PropertyKnowledge


class PropertySerializer(serializers.ModelSerializer):
    """Serializer for Property model"""
    
    class Meta:
        model = Property
        fields = ['id', 'name', 'property_code', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class EmergencyContactSerializer(serializers.Serializer):
    """Serializer for emergency contact objects"""
    name = serializers.CharField(max_length=255)
    phone = serializers.CharField(max_length=50)
    role = serializers.CharField(max_length=100, required=False, allow_blank=True)


class PropertyKnowledgeSerializer(serializers.ModelSerializer):
    """Serializer for PropertyKnowledge - handles form data"""
    property = PropertySerializer(read_only=True)
    emergency_contacts = EmergencyContactSerializer(many=True, required=False)
    
    class Meta:
        model = PropertyKnowledge
        fields = [
            'id',
            'property',
            'check_in_instructions',
            'check_in_time',
            'door_code_info',
            'check_out_instructions',
            'check_out_time',
            'wifi_ssid',
            'wifi_password',
            'wifi_troubleshooting',
            'parking_instructions',
            'house_rules',
            'cleaning_schedule',
            'extra_cleaning_request',
            'trash_instructions',
            'emergency_contacts',
            'property_address',
            'appliance_instructions',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_emergency_contacts(self, value):
        """Validate emergency contacts structure"""
        if not isinstance(value, list):
            raise serializers.ValidationError("Emergency contacts must be a list")
        
        for contact in value:
            if 'name' not in contact or 'phone' not in contact:
                raise serializers.ValidationError(
                    "Each contact must have 'name' and 'phone' fields"
                )
        
        return value


class PropertyKnowledgeJSONSerializer(serializers.Serializer):
    """Serializer for JSON upload format"""
    property_id = serializers.UUIDField(required=False)
    property_code = serializers.CharField(required=False, max_length=100)
    
    check_in = serializers.DictField(required=False, child=serializers.CharField(allow_blank=True))
    check_out = serializers.DictField(required=False, child=serializers.CharField(allow_blank=True))
    wifi = serializers.DictField(required=False, child=serializers.CharField(allow_blank=True))
    parking = serializers.CharField(required=False, allow_blank=True)
    house_rules = serializers.CharField(required=False, allow_blank=True)
    cleaning = serializers.DictField(required=False, child=serializers.CharField(allow_blank=True))
    trash = serializers.CharField(required=False, allow_blank=True)
    emergency = serializers.DictField(required=False)
    appliances = serializers.CharField(required=False, allow_blank=True)
    
    def validate(self, data):
        """Validate that either property_id or property_code is provided"""
        if 'property_id' not in data and 'property_code' not in data:
            raise serializers.ValidationError(
                "Either 'property_id' or 'property_code' must be provided"
            )
        return data
    
    def to_knowledge_object(self, property_obj):
        """Convert JSON format to PropertyKnowledge model fields"""
        data = self.validated_data
        
        knowledge_data = {
            'property': property_obj,
        }
        
        # Check-in
        if 'check_in' in data:
            knowledge_data['check_in_instructions'] = data['check_in'].get('instructions', '')
            knowledge_data['check_in_time'] = data['check_in'].get('time', '')
            knowledge_data['door_code_info'] = data['check_in'].get('door_code_info', '')
        
        # Check-out
        if 'check_out' in data:
            knowledge_data['check_out_instructions'] = data['check_out'].get('instructions', '')
            knowledge_data['check_out_time'] = data['check_out'].get('time', '')
        
        # WiFi
        if 'wifi' in data:
            knowledge_data['wifi_ssid'] = data['wifi'].get('ssid', '')
            knowledge_data['wifi_password'] = data['wifi'].get('password', '')
            knowledge_data['wifi_troubleshooting'] = data['wifi'].get('troubleshooting', '')
        
        # Simple fields
        if 'parking' in data:
            knowledge_data['parking_instructions'] = data['parking']
        
        if 'house_rules' in data:
            knowledge_data['house_rules'] = data['house_rules']
        
        if 'trash' in data:
            knowledge_data['trash_instructions'] = data['trash']
        
        if 'appliances' in data:
            knowledge_data['appliance_instructions'] = data['appliances']
        
        # Cleaning
        if 'cleaning' in data:
            knowledge_data['cleaning_schedule'] = data['cleaning'].get('schedule', '')
            knowledge_data['extra_cleaning_request'] = data['cleaning'].get('extra_request', '')
        
        # Emergency
        if 'emergency' in data:
            emergency = data['emergency']
            knowledge_data['emergency_contacts'] = emergency.get('contacts', [])
            knowledge_data['property_address'] = emergency.get('address', '')
        
        return knowledge_data