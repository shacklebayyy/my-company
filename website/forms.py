from django import forms
from .models import ConsultationRequest, ContactMessage


class ConsultationForm(forms.ModelForm):
    class Meta:
        model = ConsultationRequest
        fields = ['name', 'email', 'phone', 'organization', 'service_interest', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Your full name',
                'id': 'id_consult_name',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-input',
                'placeholder': 'your@email.com',
                'id': 'id_consult_email',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': '+254 700 000 000',
                'id': 'id_consult_phone',
            }),
            'organization': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Organization / Company name',
                'id': 'id_consult_org',
            }),
            'service_interest': forms.Select(attrs={
                'class': 'form-select',
                'id': 'id_consult_service',
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'Tell us about your project or challenge...',
                'rows': 5,
                'id': 'id_consult_message',
            }),
        }
        labels = {
            'name': 'Full Name',
            'email': 'Email Address',
            'phone': 'Phone Number',
            'organization': 'Organization',
            'service_interest': 'Service Interest',
            'message': 'Tell us about your needs',
        }


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Your full name',
                'id': 'id_contact_name',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-input',
                'placeholder': 'your@email.com',
                'id': 'id_contact_email',
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Subject',
                'id': 'id_contact_subject',
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'Your message...',
                'rows': 5,
                'id': 'id_contact_message',
            }),
        }
