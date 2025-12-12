from django.contrib import admin
from .models import Property, PropertyKnowledge


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    """Admin interface for Property model"""
    list_display = ['name', 'property_code', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'property_code']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'property_code', 'is_active')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(PropertyKnowledge)
class PropertyKnowledgeAdmin(admin.ModelAdmin):
    """Admin interface for PropertyKnowledge model"""
    list_display = ['property', 'updated_at', 'has_wifi', 'has_parking', 'has_emergency_contacts']
    list_filter = ['updated_at', 'last_synced_to_qdrant']
    search_fields = ['property__name', 'property__property_code']
    readonly_fields = ['id', 'created_at', 'updated_at', 'last_synced_to_qdrant']
    
    fieldsets = (
        ('Property', {
            'fields': ('property',)
        }),
        ('Check-in Information', {
            'fields': ('check_in_instructions', 'check_in_time', 'door_code_info'),
            'classes': ('collapse',)
        }),
        ('Check-out Information', {
            'fields': ('check_out_instructions', 'check_out_time'),
            'classes': ('collapse',)
        }),
        ('WiFi Information', {
            'fields': ('wifi_ssid', 'wifi_password', 'wifi_troubleshooting'),
            'classes': ('collapse',)
        }),
        ('Parking', {
            'fields': ('parking_instructions',),
            'classes': ('collapse',)
        }),
        ('House Rules', {
            'fields': ('house_rules',),
            'classes': ('collapse',)
        }),
        ('Cleaning', {
            'fields': ('cleaning_schedule', 'extra_cleaning_request'),
            'classes': ('collapse',)
        }),
        ('Trash/Recycling', {
            'fields': ('trash_instructions',),
            'classes': ('collapse',)
        }),
        ('Emergency Information', {
            'fields': ('emergency_contacts', 'property_address'),
            'classes': ('collapse',)
        }),
        ('Appliances', {
            'fields': ('appliance_instructions',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at', 'last_synced_to_qdrant'),
            'classes': ('collapse',)
        })
    )
    
    def has_wifi(self, obj):
        """Check if WiFi info is available"""
        return bool(obj.wifi_ssid and obj.wifi_password)
    has_wifi.boolean = True
    has_wifi.short_description = 'WiFi Configured'
    
    def has_parking(self, obj):
        """Check if parking info is available"""
        return bool(obj.parking_instructions)
    has_parking.boolean = True
    has_parking.short_description = 'Parking Info'
    
    def has_emergency_contacts(self, obj):
        """Check if emergency contacts are available"""
        return bool(obj.emergency_contacts and len(obj.emergency_contacts) > 0)
    has_emergency_contacts.boolean = True
    has_emergency_contacts.short_description = 'Emergency Contacts'