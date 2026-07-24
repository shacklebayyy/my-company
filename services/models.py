import uuid
from django.db import models
from django.conf import settings


class ServiceCategory(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=10, default='💼')  # emoji icon
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = 'Service Categories'
        ordering = ['sort_order', 'name']

    def __str__(self):
        return self.name


class ServiceRequest(models.Model):
    URGENCY_CHOICES = [
        ('LOW', 'Low — Within a month'),
        ('MEDIUM', 'Medium — Within 2 weeks'),
        ('HIGH', 'High — Within a week'),
        ('CRITICAL', 'Critical — ASAP'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending Review'),
        ('UNDER_REVIEW', 'Under Review'),
        ('IN_DISCUSSION', 'In Discussion'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    STATUS_COLORS = {
        'PENDING': 'warning',
        'UNDER_REVIEW': 'info',
        'IN_DISCUSSION': 'primary',
        'APPROVED': 'success',
        'REJECTED': 'danger',
        'IN_PROGRESS': 'primary',
        'COMPLETED': 'success',
        'CANCELLED': 'secondary',
    }

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ref_number = models.CharField(max_length=20, unique=True, blank=True)
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='service_requests'
    )
    company = models.ForeignKey(
        'accounts.Company', on_delete=models.CASCADE,
        related_name='service_requests'
    )
    category = models.ForeignKey(
        ServiceCategory, on_delete=models.SET_NULL,
        null=True, related_name='requests'
    )
    title = models.CharField(max_length=400)
    description = models.TextField()
    attachment = models.FileField(upload_to='request_attachments/', blank=True, null=True)
    budget_range = models.CharField(max_length=200, blank=True)
    urgency = models.CharField(max_length=10, choices=URGENCY_CHOICES, default='MEDIUM')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    admin_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.ref_number}] {self.title}"

    def save(self, *args, **kwargs):
        if not self.ref_number:
            import random
            self.ref_number = f"REQ-{random.randint(10000, 99999)}"
        super().save(*args, **kwargs)

    @property
    def status_badge(self):
        return self.STATUS_COLORS.get(self.status, 'secondary')

    @property
    def comment_count(self):
        return self.comments.count()


class ServiceRequestComment(models.Model):
    request = models.ForeignKey(
        ServiceRequest, on_delete=models.CASCADE, related_name='comments'
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    message = models.TextField()
    attachment = models.FileField(upload_to='comment_attachments/', blank=True, null=True)
    is_internal = models.BooleanField(default=False)  # Internal staff notes
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Comment on {self.request.ref_number} by {self.sender.get_full_name()}"
class HostingPlan(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField()
    price_monthly = models.DecimalField(max_digits=12, decimal_places=2)
    price_yearly = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, default='KES')
    
    # Features (comma separated or JSON)
    features = models.TextField(help_text="One feature per line")
    
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sort_order', 'price_monthly']

    def __str__(self):
        return f"{self.name} ({self.price_monthly} / mo)"

    @property
    def feature_list(self):
        return [f.strip() for f in self.features.split('\n') if f.strip()]
class Subscription(models.Model):
    CYCLE_CHOICES = [('MONTHLY', 'Monthly'), ('YEARLY', 'Yearly')]
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('PAST_DUE', 'Past Due'),
        ('CANCELLED', 'Cancelled'),
        ('EXPIRED', 'Expired')
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey(HostingPlan, on_delete=models.PROTECT, related_name='subscriptions')
    billing_cycle = models.CharField(max_length=10, choices=CYCLE_CHOICES, default='MONTHLY')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    next_billing_date = models.DateField()
    
    # Store Paystack authorization code for recurring charges
    paystack_auth_code = models.CharField(max_length=100, blank=True, null=True)
    
    is_auto_renew = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email} - {self.plan.name} ({self.status})"

    @property
    def is_active(self):
        return self.status == 'ACTIVE' and (not self.next_billing_date or self.next_billing_date >= timezone.now().date())
