"""
Seed script — Shackle Enterprise Portal
Run: python manage.py shell < seed.py
"""
import os
import secrets
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shackle_enterprise.settings')

from services.models import ServiceCategory
from django.contrib.auth import get_user_model

User = get_user_model()

# Service Categories
categories = [
    ('Custom Software Development', '💻', 'custom-software-development', 'Tailored software solutions built around your workflow.', 1),
    ('Enterprise Systems (ERP/CRM)', '🏢', 'enterprise-systems', 'ERP, CRM, HR, payroll and management platforms.', 2),
    ('Water & Utility Billing', '💧', 'water-utility-billing', 'Water billing, meter reading, customer portals.', 3),
    ('Website & Portal Development', '🌐', 'website-portal-development', 'Professional websites, portals, and booking systems.', 4),
    ('Hosting & Infrastructure', '☁️', 'hosting-infrastructure', 'VPS hosting, cloud deployment, server management.', 5),
    ('Consulting & Advisory', '📊', 'consulting-advisory', 'Technology audits, architecture planning, strategy.', 6),
    ('School Management System', '🎓', 'school-management-system', 'Student records, fees, exams, and parent portals.', 7),
    ('Healthcare Management', '🏥', 'healthcare-management', 'Patient records, appointments, billing, pharmacy.', 8),
    ('Developer Hiring', '👨‍💻', 'developer-hiring', 'Hire dedicated developers for your internal projects.', 9),
    ('Data & Analytics', '📈', 'data-analytics', 'Dashboards, reporting, business intelligence.', 10),
]

created = 0
for name, icon, slug, desc, order in categories:
    obj, is_new = ServiceCategory.objects.get_or_create(
        slug=slug,
        defaults={'name': name, 'icon': icon, 'description': desc, 'sort_order': order}
    )
    if is_new:
        created += 1

print(f"✅ Created {created} service categories ({len(categories) - created} already existed).")

# Admin superuser
if not User.objects.filter(email='admin@shackle.com').exists():
    password = secrets.token_urlsafe(16)
    User.objects.create_superuser(
        username='admin',
        email='admin@shackle.com',
        password=password,
        first_name='Admin',
        last_name='Shackle',
        role='ADMIN',
        is_verified=True,
    )
    print(f"✅ Superuser created: admin@shackle.com / {password}")
    print("   Save this password now — it will not be shown again.")
else:
    print("ℹ️  Superuser already exists.")

print("\n🚀 Seed complete! Run: python manage.py runserver")
