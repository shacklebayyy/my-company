from services.models import HostingPlan

# Update plans with specific technical details provided by user
updates = [
    {
        'name': 'Starter Shared',
        'display_name': 'Starter Shared Hosting',
        'description': 'Reliable shared hosting for personal projects and small sites. Note: No cPanel provided.',
        'features': '1 Website\nShared Resources\nCustom Control Panel\nFree SSL Certificate\nManaged Setup'
    },
    {
        'name': 'Business VPS',
        'display_name': 'Managed Business VPS',
        'description': 'High-performance VPS for growing businesses. Fully managed by our expert team. No cPanel needed.',
        'features': 'Dedicated Resources\nManaged VPS\nSSH Root Access\nWeekly Backups\nBusiness Emails\nPerformance Optimized'
    },
    {
        'name': 'Enterprise VPS',
        'display_name': 'Enterprise Managed VPS',
        'description': 'Elite dedicated virtual resources for mission-critical applications. 24/7 premium management.',
        'features': 'Unlimited Websites\n500GB NVMe Storage\n24/7 Premium Management\nDaily Backups\nAdvanced Security Layer\nFull Redundancy'
    }
]

# We'll update by name matching or just replace all
HostingPlan.objects.all().delete()

for p in updates:
    HostingPlan.objects.create(
        name=p['display_name'],
        description=p['description'],
        price_monthly=1500 if 'Starter' in p['name'] else (4500 if 'Business' in p['name'] else 12000),
        price_yearly=15000 if 'Starter' in p['name'] else (45000 if 'Business' in p['name'] else 120000),
        features=p['features'],
        is_active=True
    )

print("Hosting plans updated with technical specs: Shared vs VPS, Managed, No cPanel.")
