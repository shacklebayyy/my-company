from allauth.socialaccount.models import SocialApp

app = SocialApp.objects.filter(provider='google').first()
if app:
    app.client_id = '96598481896-2p75e8p0k4eshq1hp5guo9a5voqoim5g.apps.googleusercontent.com'
    app.save()
    print("Client ID updated.")
    
