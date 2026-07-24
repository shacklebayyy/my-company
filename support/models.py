import uuid
from django.db import models
from django.conf import settings


class SupportTicket(models.Model):
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]

    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('IN_PROGRESS', 'In Progress'),
        ('WAITING', 'Waiting on Client'),
        ('RESOLVED', 'Resolved'),
        ('CLOSED', 'Closed'),
    ]

    STATUS_COLORS = {
        'OPEN': 'warning',
        'IN_PROGRESS': 'primary',
        'WAITING': 'info',
        'RESOLVED': 'success',
        'CLOSED': 'secondary',
    }

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket_number = models.CharField(max_length=20, unique=True, blank=True)
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='tickets'
    )
    company = models.ForeignKey(
        'accounts.Company', on_delete=models.CASCADE, related_name='tickets'
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='assigned_tickets'
    )
    related_project = models.ForeignKey(
        'projects.Project', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='tickets'
    )
    subject = models.CharField(max_length=400)
    message = models.TextField()
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN')
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.ticket_number}] {self.subject}"

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            import random
            self.ticket_number = f"TKT-{random.randint(10000, 99999)}"
        super().save(*args, **kwargs)

    @property
    def status_badge(self):
        return self.STATUS_COLORS.get(self.status, 'secondary')

    @property
    def reply_count(self):
        return self.replies.count()


class TicketReply(models.Model):
    ticket = models.ForeignKey(
        SupportTicket, on_delete=models.CASCADE, related_name='replies'
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    message = models.TextField()
    attachment = models.FileField(upload_to='ticket_attachments/', blank=True, null=True)
    is_internal = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Reply on {self.ticket.ticket_number} by {self.sender.get_full_name()}"
