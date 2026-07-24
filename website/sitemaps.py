from django.contrib import sitemaps
from django.urls import reverse

class StaticViewSitemap(sitemaps.Sitemap):
    priority = 1.0
    changefreq = 'weekly'

    def items(self):
        # Add 'home' and any other main landing page URLs
        return ['home', 'book_consultation', 'contact', 'downloads']

    def location(self, item):
        return reverse(item)
