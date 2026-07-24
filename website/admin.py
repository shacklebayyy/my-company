from django.contrib import admin
from .models import ConsultationRequest, ContactMessage


@admin.register(ConsultationRequest)
class ConsultationRequestAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'organization', 'service_interest', 'status', 'submitted_at']
    list_filter = ['status', 'service_interest', 'submitted_at']
    search_fields = ['name', 'email', 'organization', 'message']
    readonly_fields = ['submitted_at', 'updated_at']
    list_editable = ['status']
    ordering = ['-submitted_at']

    fieldsets = (
        ('Contact Information', {
            'fields': ('name', 'email', 'phone', 'organization')
        }),
        ('Request Details', {
            'fields': ('service_interest', 'message')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Timestamps', {
            'fields': ('submitted_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'is_read', 'received_at']
    list_filter = ['is_read', 'received_at']
    search_fields = ['name', 'email', 'subject', 'message']
    readonly_fields = ['received_at']
    list_editable = ['is_read']
    ordering = ['-received_at']
