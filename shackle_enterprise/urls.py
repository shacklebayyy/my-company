"""Root URL Configuration — Shackle Enterprise."""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from website.sitemaps import StaticViewSitemap
from django.views.generic import TemplateView

sitemaps = {
    'static': StaticViewSitemap,
}

# Customize admin
admin.site.site_header = "Shackle Enterprise Admin"
admin.site.site_title = "Shackle Enterprise"
admin.site.index_title = "Portal Administration"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('allauth.urls')),
    path('', include('website.urls')),
    path('portal/', include('accounts.urls')),
    path('portal/services/', include('services.urls')),
    path('portal/proposals/', include('proposals.urls')),
    path('portal/projects/', include('projects.urls')),
    path('portal/support/', include('support.urls')),
    
    # SEO
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    path('robots.txt', TemplateView.as_view(template_name="robots.txt", content_type="text/plain")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
