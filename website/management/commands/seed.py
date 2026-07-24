"""Management command to seed initial data."""
from django.core.management.base import BaseCommand
from services.models import ServiceCategory
from django.contrib.auth import get_user_model

User = get_user_model()

CATEGORIES = [
    ('Custom Software Development', 'laptop', 'custom-software-development', 'Tailored software built around your workflow.', 1),
    ('Enterprise Systems (ERP/CRM)', 'office', 'enterprise-systems', 'ERP, CRM, HR, payroll and management platforms.', 2),
    ('Water & Utility Billing', 'droplet', 'water-utility-billing', 'Water billing, meter reading, customer portals.', 3),
    ('Website & Portal Development', 'globe', 'website-portal-development', 'Professional websites, portals, booking systems.', 4),
    ('Hosting & Infrastructure', 'cloud', 'hosting-infrastructure', 'VPS hosting, cloud deployment, server management.', 5),
    ('Consulting & Advisory', 'chart', 'consulting-advisory', 'Technology audits, architecture planning, strategy.', 6),
    ('School Management System', 'school', 'school-management-system', 'Student records, fees, exams, parent portals.', 7),
    ('Healthcare Management', 'health', 'healthcare-management', 'Patient records, appointments, billing, pharmacy.', 8),
    ('Developer Hiring', 'code', 'developer-hiring', 'Hire dedicated developers for your internal projects.', 9),
    ('Data & Analytics', 'analytics', 'data-analytics', 'Dashboards, reporting, business intelligence.', 10),
]

ICONS = {
    'laptop': '\U0001f4bb', 'office': '\U0001f3e2', 'droplet': '\U0001f4a7',
    'globe': '\U0001f310', 'cloud': '\u2601\ufe0f', 'chart': '\U0001f4ca',
    'school': '\U0001f393', 'health': '\U0001f3e5', 'code': '\U0001f468\u200d\U0001f4bb',
    'analytics': '\U0001f4c8',
}


class Command(BaseCommand):
    help = 'Seed the database with initial service categories and admin user.'

    def handle(self, *args, **options):
        created = 0
        for name, icon_key, slug, desc, order in CATEGORIES:
            icon = ICONS.get(icon_key, '\U0001f4bc')
            obj, is_new = ServiceCategory.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'icon': icon, 'description': desc, 'sort_order': order}
            )
            if is_new:
                created += 1
                self.stdout.write(f"  + {name}")

        self.stdout.write(self.style.SUCCESS(f"Created {created} service categories."))

        if not User.objects.filter(email='admin@shackle.com').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@shackle.com',
                password='Admin@2026',
                first_name='Admin',
                last_name='Shackle',
                role='ADMIN',
                is_verified=True,
            )
            self.stdout.write(self.style.SUCCESS("Superuser created: admin@shackle.com / Admin@2026"))
        else:
            self.stdout.write("Superuser already exists.")

        self.stdout.write(self.style.SUCCESS("Seed complete!"))
