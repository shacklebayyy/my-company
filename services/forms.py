from django import forms
from .models import ServiceRequest, ServiceRequestComment, HostingPlan

class ServiceRequestForm(forms.ModelForm):
    class Meta:
        model = ServiceRequest
        fields = ['category', 'title', 'description', 'urgency']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-input'}),
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Brief title of your request'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 5, 'placeholder': 'Provide as much detail as possible...'}),
            'urgency': forms.Select(attrs={'class': 'form-input'}),
        }

class ServiceRequestCommentForm(forms.ModelForm):
    class Meta:
        model = ServiceRequestComment
        fields = ['message', 'attachment', 'is_internal']
        widgets = {
            'message': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Type your message...'}),
            'is_internal': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }

class HostingPlanForm(forms.ModelForm):
    class Meta:
        model = HostingPlan
        fields = ['name', 'description', 'price_monthly', 'price_yearly', 'features', 'is_active', 'sort_order']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'price_monthly': forms.NumberInput(attrs={'class': 'form-input'}),
            'price_yearly': forms.NumberInput(attrs={'class': 'form-input'}),
            'features': forms.Textarea(attrs={'class': 'form-input', 'rows': 5, 'placeholder': 'Enter one feature per line'}),
            'sort_order': forms.NumberInput(attrs={'class': 'form-input'}),
        }
