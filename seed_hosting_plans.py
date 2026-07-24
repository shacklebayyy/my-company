from services.models import HostingPlan

# Create default hosting plans
plans_to_create = [
    {
        'name': 'Starter Cloud',
        'description': 'Perfect for personal sites and small blogs.',
        'price_monthly': 1500,
        'price_yearly': 15000,
        'features': '1 Website\n10GB SSD Storage\nFree SSL Certificate\nStandard Support'
    },
    {
        'name': 'Business Pro',
        'description': 'Scalable hosting for growing businesses.',
        'price_monthly': 4500,
        'price_yearly': 45000,
        'features': '5 Websites\n50GB NVMe Storage\nPriority Support\nWeekly Backups\nBusiness Emails'
    },
    {
        'name': 'Enterprise Elite',
        'description': 'High-performance dedicated resources for high-traffic apps.',
        'price_monthly': 12000,
        'price_yearly': 120000,
        'features': 'Unlimited Websites\n500GB NVMe Storage\n24/7 Dedicated Support\nDaily Backups\nAdvanced Security'
    }
]

for plan in plans_to_create:
    HostingPlan.objects.get_or_create(
        name=plan['name'],
        defaults={
            'description': plan['description'],
            'price_monthly': plan['price_monthly'],
            'price_yearly': plan['price_yearly'],
            'features': plan['features'],
            'is_active': True
        }
    )

print("Default hosting plans created successfully!")
