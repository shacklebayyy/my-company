from django.contrib import admin
from .models import Proposal, Invoice


@admin.register(Proposal)
class ProposalAdmin(admin.ModelAdmin):
    list_display = ['ref_number', 'title', 'request', 'estimated_cost', 'currency', 'status', 'created_at']
    list_filter = ['status', 'currency', 'created_at']
    search_fields = ['ref_number', 'title', 'request__ref_number']
    list_editable = ['status']
    readonly_fields = ['ref_number', 'created_at', 'updated_at']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'company', 'amount', 'amount_paid', 'currency', 'status', 'due_date']
    list_filter = ['status', 'currency', 'due_date']
    search_fields = ['invoice_number', 'company__name', 'payment_reference']
    list_editable = ['status']
    readonly_fields = ['invoice_number', 'created_at', 'updated_at']
