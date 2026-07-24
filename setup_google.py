from allauth.socialaccount.models import SocialApp
from django.contrib.sites.models import Site

site, _ = Site.objects.get_or_create(id=1, defaults={'domain': 'example.com', 'name': 'example.com'})

app, created = SocialApp.objects.get_or_create(
    provider='google',
    name='Google Auth',
    client_id='YOUR_GOOGLE_CLIENT_ID',
    secret='YOUR_GOOGLE_CLIENT_SECRET'
)
app.sites.add(site)
print("Google SocialApp created.")
