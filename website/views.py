from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from .forms import ConsultationForm, ContactForm
from accounts.models import Notification, User
from projects.models import Project
from services.models import ServiceRequest
from shackle_enterprise.emails import send_shackle_email
from django.conf import settings


def home(request):
    """Main landing page view."""
    consult_form = ConsultationForm()
    contact_form = ContactForm()
    
    # Dynamic stats for landing page
    total_projects = Project.objects.filter(status='COMPLETED').count() + 45 # Baseline + actual
    active_projects = Project.objects.filter(status__in=['PLANNING', 'ACTIVE']).count()

    context = {
        'consult_form': consult_form,
        'contact_form': contact_form,
        'total_systems': total_projects,
        'page_title': 'Shackle Enterprise — Technology Expertise for Organizations Without Technical Teams',
        'meta_description': (
            'Shackle Enterprise provides end-to-end technology solutions for organizations '
            'without technical teams. Custom software, enterprise systems, utility platforms, '
            'cloud infrastructure, and consulting services.'
        ),
    }
    return render(request, 'website/home.html', context)


@require_http_methods(["POST"])
def book_consultation(request):
    """Handle consultation booking form submission."""
    form = ConsultationForm(request.POST)
    if form.is_valid():
        consult = form.save()
        
        # Notify Staff
        staff_users = User.objects.filter(role__in=['ADMIN', 'DEVELOPER', 'SUPPORT', 'MANAGER'])
        for staff in staff_users:
            Notification.objects.create(
                user=staff,
                notification_type='ticket',
                title=f"New Consultation: {consult.name}",
                message=f"{consult.organization} is interested in {consult.get_service_interest_display()}.",
                link='/admin/website/consultationrequest/',
            )
            
        # Notify Admin via Email
        try:
            recipients = [settings.EMAIL_HOST_USER, 'enterpriceshackle@gmail.com']
            send_shackle_email(
                subject=f"🚀 NEW LEAD: Consultation for {consult.organization or consult.name}",
                template_name='emails/admin_new_lead.html',
                context={
                    'lead_name': consult.name,
                    'lead_email': consult.email,
                    'lead_organization': consult.organization,
                    'service': consult.get_service_interest_display(),
                    'message': consult.message,
                    'type': 'Consultation Booking'
                },
                recipient_list=recipients
            )
        except Exception as e:
            import traceback
            messages.warning(request, f"⚠️ Database saved, but email failed: {str(e)}")
            traceback.print_exc()
            
        messages.success(
            request,
            "✅ Thank you! We've received your consultation request and will be in touch within 24 hours."
        )
    else:
        messages.error(
            request,
            "❌ Please correct the errors below and try again."
        )
    return redirect('home')


@require_http_methods(["POST"])
def contact(request):
    """Handle general contact form submission."""
    form = ContactForm(request.POST)
    if form.is_valid():
        msg = form.save()
        
        # Notify Staff
        staff_users = User.objects.filter(role__in=['ADMIN', 'DEVELOPER', 'SUPPORT', 'MANAGER'])
        for staff in staff_users:
            Notification.objects.create(
                user=staff,
                notification_type='ticket',
                title=f"New Website Message: {msg.subject}",
                message=f"Received from {msg.name} ({msg.email})",
                link='/admin/website/contactmessage/',
            )
            
        # Notify Admin via Email
        try:
            recipients = [settings.EMAIL_HOST_USER, 'enterpriceshackle@gmail.com']
            send_shackle_email(
                subject=f"📧 NEW MESSAGE: {msg.subject}",
                template_name='emails/admin_new_lead.html',
                context={
                    'lead_name': msg.name,
                    'lead_email': msg.email,
                    'subject': msg.subject,
                    'message': msg.message,
                    'type': 'Contact Form'
                },
                recipient_list=recipients
            )
        except Exception as e:
            import traceback
            messages.warning(request, f"⚠️ Message saved, but email failed: {str(e)}")
            traceback.print_exc()
            
        messages.success(
            request,
            "✅ Message sent! We'll get back to you as soon as possible."
        )
    else:
        messages.error(
            request,
            "❌ Please check your details and try again."
        )
    return redirect('home')


def downloads(request):
    """Downloads and Publications page."""
    context = {
        'page_title': 'Downloads & Publications | Shackle Enterprise',
        'meta_description': 'Access our official reports, tariff structures, application forms, and quarterly publications.',
    }
    return render(request, 'website/publications.html', context)
