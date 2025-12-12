from django.db import models
from django.contrib.auth.models import User
import uuid


class Property(models.Model):
    """Main property model - represents a listing/unit"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, help_text="Property name (e.g., Ocean View Apt #12)")
    property_code = models.CharField(max_length=100, unique=True, help_text="Unique identifier for property")
    # owner field removed for POC
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Properties"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.property_code})"


class PropertyKnowledge(models.Model):
    """Stores all property-specific information for the chatbot"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    property = models.OneToOneField(Property, on_delete=models.CASCADE, related_name='knowledge')
    
    # Check-in Information
    check_in_instructions = models.TextField(
        blank=True, 
        null=True,
        help_text="Step-by-step check-in instructions"
    )
    check_in_time = models.CharField(
        max_length=50, 
        blank=True, 
        null=True,
        help_text="e.g., 3:00 PM"
    )
    door_code_info = models.TextField(
        blank=True, 
        null=True,
        help_text="Door code or key pickup instructions"
    )
    
    # Check-out Information
    check_out_instructions = models.TextField(
        blank=True, 
        null=True,
        help_text="Check-out instructions"
    )
    check_out_time = models.CharField(
        max_length=50, 
        blank=True, 
        null=True,
        help_text="e.g., 11:00 AM"
    )
    
    # WiFi Information
    wifi_ssid = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        help_text="WiFi network name"
    )
    wifi_password = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        help_text="WiFi password"
    )
    wifi_troubleshooting = models.TextField(
        blank=True, 
        null=True,
        help_text="WiFi troubleshooting steps"
    )
    
    # Parking Information
    parking_instructions = models.TextField(
        blank=True, 
        null=True,
        help_text="Parking location and instructions"
    )
    
    # House Rules
    house_rules = models.TextField(
        blank=True, 
        null=True,
        help_text="Quiet hours, pets, smoking policies, etc."
    )
    
    # Cleaning Information
    cleaning_schedule = models.TextField(
        blank=True, 
        null=True,
        help_text="Regular cleaning schedule"
    )
    extra_cleaning_request = models.TextField(
        blank=True, 
        null=True,
        help_text="How to request extra cleaning"
    )
    
    # Trash/Recycling
    trash_instructions = models.TextField(
        blank=True, 
        null=True,
        help_text="Trash and recycling instructions"
    )
    
    # Emergency Information
    emergency_contacts = models.JSONField(
        default=list,
        blank=True,
        help_text="List of emergency contacts with name, phone, role"
    )
    property_address = models.TextField(
        blank=True, 
        null=True,
        help_text="Full property address for emergencies"
    )
    
    # Appliances & Other Info
    appliance_instructions = models.TextField(
        blank=True, 
        null=True,
        help_text="How to use appliances (TV, AC, heating, etc.)"
    )
    
    # Metadata
    last_synced_to_qdrant = models.DateTimeField(blank=True, null=True)
    content_hash = models.CharField(max_length=64, blank=True, null=True, help_text="MD5 hash of content for change detection")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Property Knowledge"

    def __str__(self):
        return f"Knowledge for {self.property.name}"
    
    def to_dict(self):
        """Convert model to dictionary for easy serialization"""
        return {
            'property_id': str(self.property.id),
            'property_code': self.property.property_code,
            'check_in': {
                'instructions': self.check_in_instructions,
                'time': self.check_in_time,
                'door_code_info': self.door_code_info
            },
            'check_out': {
                'instructions': self.check_out_instructions,
                'time': self.check_out_time
            },
            'wifi': {
                'ssid': self.wifi_ssid,
                'password': self.wifi_password,
                'troubleshooting': self.wifi_troubleshooting
            },
            'parking': self.parking_instructions,
            'house_rules': self.house_rules,
            'cleaning': {
                'schedule': self.cleaning_schedule,
                'extra_request': self.extra_cleaning_request
            },
            'trash': self.trash_instructions,
            'emergency': {
                'contacts': self.emergency_contacts,
                'address': self.property_address
            },
            'appliances': self.appliance_instructions,
            'updated_at': self.updated_at.isoformat()
        }