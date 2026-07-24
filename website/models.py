from django.db import models


class ConsultationRequest(models.Model):
    """Model for storing consultation booking requests from the website."""

    STATUS_CHOICES = [
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    SERVICE_CHOICES = [
        ('custom_software', 'Custom Software Development'),
        ('enterprise_systems', 'Enterprise Systems'),
        ('utility_billing', 'Utility & Billing Systems'),
        ('website_portal', 'Website & Portal Development'),
        ('hosting_infrastructure', 'Hosting & Infrastructure'),
        ('consulting_advisory', 'Consulting & Advisory'),
        ('other', 'Other / Not Sure'),
    ]

    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    organization = models.CharField(max_length=300, blank=True)
    service_interest = models.CharField(
        max_length=50, choices=SERVICE_CHOICES, default='other'
    )
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-submitted_at']
        verbose_name = 'Consultation Request'
        verbose_name_plural = 'Consultation Requests'

    def __str__(self):
        return f"{self.name} ({self.email}) — {self.get_service_interest_display()}"


class ContactMessage(models.Model):
    """General contact/enquiry messages."""

    name = models.CharField(max_length=200)
    email = models.EmailField()
    subject = models.CharField(max_length=300)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-received_at']
        verbose_name = 'Contact Message'
        verbose_name_plural = 'Contact Messages'

    def __str__(self):
        return f"{self.name} — {self.subject}"
