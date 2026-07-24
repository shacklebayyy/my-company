from django import forms
from .models import SupportTicket, TicketReply
from projects.models import Project


class SupportTicketForm(forms.ModelForm):
    class Meta:
        model = SupportTicket
        fields = ['subject', 'message', 'priority', 'related_project']
        widgets = {
            'subject': forms.TextInput(attrs={'class': 'portal-input', 'placeholder': 'Brief description of the issue'}),
            'message': forms.Textarea(attrs={'class': 'portal-textarea', 'rows': 5, 'placeholder': 'Describe the issue in detail...'}),
            'priority': forms.Select(attrs={'class': 'portal-select'}),
            'related_project': forms.Select(attrs={'class': 'portal-select'}),
        }

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['related_project'].queryset = Project.objects.filter(client=user)
        self.fields['related_project'].required = False
        self.fields['related_project'].label = 'Related Project (optional)'


class TicketReplyForm(forms.ModelForm):
    class Meta:
        model = TicketReply
        fields = ['message', 'attachment']
        widgets = {
            'message': forms.Textarea(attrs={'class': 'portal-textarea', 'rows': 3, 'placeholder': 'Type your reply...'}),
        }
        labels = {'attachment': 'Attach a file (optional)'}
