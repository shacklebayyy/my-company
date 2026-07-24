import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class Company(models.Model):
    INDUSTRY_CHOICES = [
        ('water_utility', 'Water & Utility'),
        ('education', 'Education'),
        ('healthcare', 'Healthcare'),
        ('government', 'Government'),
        ('ngo', 'NGO / Non-Profit'),
        ('retail', 'Retail & Commerce'),
        ('manufacturing', 'Manufacturing / SME'),
        ('distribution', 'Distribution & Logistics'),
        ('finance', 'Finance & Banking'),
        ('hospitality', 'Hospitality & Tourism'),
        ('other', 'Other'),
    ]

    SIZE_CHOICES = [
        ('1-10', '1–10 employees'),
        ('11-50', '11–50 employees'),
        ('51-200', '51–200 employees'),
        ('201-500', '201–500 employees'),
        ('500+', '500+ employees'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=300)
    industry = models.CharField(max_length=50, choices=INDUSTRY_CHOICES, default='other')
    size = models.CharField(max_length=20, choices=SIZE_CHOICES, blank=True)
    address = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Companies'
        ordering = ['name']

    def __str__(self):
        return self.name


class User(AbstractUser):
    ROLE_CHOICES = [
        ('CLIENT', 'Client'),
        ('ADMIN', 'Administrator'),
        ('DEVELOPER', 'Developer'),
        ('SUPPORT', 'Support Agent'),
        ('MANAGER', 'Project Manager'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=30, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='CLIENT')
    company = models.ForeignKey(
        Company, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='members'
    )
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True)
    is_verified = models.BooleanField(default=False)
    otp_code = models.CharField(max_length=6, blank=True)
    otp_expiry = models.DateTimeField(null=True, blank=True)
    last_seen = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"

    def get_full_name(self):
        name = f"{self.first_name} {self.last_name}".strip()
        return name or self.email

    @property
    def is_client(self):
        return self.role == 'CLIENT'

    @property
    def is_staff_member(self):
        return self.role in ('ADMIN', 'DEVELOPER', 'SUPPORT', 'MANAGER')

    def generate_otp(self):
        import random
        self.otp_code = str(random.randint(100000, 999999))
        self.otp_expiry = timezone.now() + timezone.timedelta(minutes=10)
        self.save(update_fields=['otp_code', 'otp_expiry'])
        return self.otp_code

    def verify_otp(self, code):
        if self.otp_code == code and self.otp_expiry and timezone.now() < self.otp_expiry:
            self.is_verified = True
            self.otp_code = ''
            self.save(update_fields=['is_verified', 'otp_code'])
            return True
        return False


class Notification(models.Model):
    TYPE_CHOICES = [
        ('info', 'Information'),
        ('success', 'Success'),
        ('warning', 'Warning'),
        ('request', 'Service Request'),
        ('proposal', 'Proposal'),
        ('project', 'Project Update'),
        ('invoice', 'Invoice'),
        ('ticket', 'Support Ticket'),
        ('message', 'New Message'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='info')
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=300, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.notification_type}] {self.title} → {self.user.email}"
