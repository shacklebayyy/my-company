from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings

def send_shackle_email(subject, template_name, context, recipient_list, attachments=None):
    """
    Sends a professional HTML email with an optional PDF/file attachment.
    """
    html_content = render_to_string(template_name, context)
    text_content = strip_tags(html_content)
    
    from_email = settings.DEFAULT_FROM_EMAIL
    
    email = EmailMultiAlternatives(subject, text_content, from_email, recipient_list)
    email.attach_alternative(html_content, "text/html")
    
    if attachments:
        for attachment in attachments:
            # attachment: {'name': 'file.pdf', 'content': bytes, 'type': 'application/pdf'}
            email.attach(attachment['name'], attachment['content'], attachment['type'])
            
    return email.send()
