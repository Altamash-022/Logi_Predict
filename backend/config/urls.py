from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("predictor.urls")),
]

from django.contrib.sitemaps.views import sitemap
from predictor.sitemaps import StaticViewSitemap

sitemaps_dict = {"static": StaticViewSitemap}
urlpatterns += [
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps_dict}, name="django.contrib.sitemaps.views.sitemap"),
]
handler404 = "predictor.views.custom_404_view"
