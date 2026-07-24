from django.contrib import admin
from .models import ServiceCategory, ServiceRequest, ServiceRequestComment


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'slug', 'is_active', 'sort_order']
    list_editable = ['is_active', 'sort_order']
    prepopulated_fields = {'slug': ('name',)}


class CommentInline(admin.TabularInline):
    model = ServiceRequestComment
    extra = 0
    readonly_fields = ['sender', 'created_at']


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ['ref_number', 'title', 'client', 'company', 'category', 'urgency', 'status', 'created_at']
    list_filter = ['status', 'urgency', 'category', 'created_at']
    search_fields = ['ref_number', 'title', 'client__email', 'company__name']
    list_editable = ['status']
    readonly_fields = ['ref_number', 'created_at', 'updated_at']
    inlines = [CommentInline]


@admin.register(ServiceRequestComment)
class ServiceRequestCommentAdmin(admin.ModelAdmin):
    list_display = ['request', 'sender', 'is_internal', 'created_at']
    list_filter = ['is_internal']
