from django import forms
from .models import Proposal, Invoice

class ProposalForm(forms.ModelForm):
    class Meta:
        model = Proposal
        fields = ['title', 'scope_of_work', 'deliverables', 'timeline', 'estimated_cost', 'currency', 'terms_and_conditions', 'valid_until']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input'}),
            'scope_of_work': forms.Textarea(attrs={'class': 'form-input', 'rows': 4}),
            'deliverables': forms.Textarea(attrs={'class': 'form-input', 'rows': 4}),
            'timeline': forms.TextInput(attrs={'class': 'form-input'}),
            'estimated_cost': forms.NumberInput(attrs={'class': 'form-input'}),
            'currency': forms.Select(choices=[('KES', 'KES'), ('USD', 'USD')], attrs={'class': 'form-input'}),
            'terms_and_conditions': forms.Textarea(attrs={'class': 'form-input', 'rows': 4}),
            'valid_until': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
        }
