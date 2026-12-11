from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticViewSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.7

    def items(self):
        return ["dashboard", "privacy", "terms", "bug_report"]

    def location(self, item):
        return reverse(item)