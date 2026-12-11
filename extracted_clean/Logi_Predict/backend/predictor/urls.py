from django.contrib.sitemaps.views import sitemap
from django.urls import path
from . import api_views
from . import views
from .sitemaps import StaticViewSitemap

sitemaps = {
    "static": StaticViewSitemap,
}

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path("reroute/<int:pk>/",
         views.reroute_shipment,
         name="reroute_shipment"),

    path("privacy/", views.privacy_view, name="privacy"),
    path("terms/", views.terms_view, name="terms"),
    path("bug-report/", views.bug_report_view, name="bug_report"),
    path("robots.txt", views.robots_txt_view, name="robots_txt"),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="django.contrib.sitemaps.views.sitemap"),

    path("api/health/", api_views.health_check),

    path("api/shipments/", api_views.shipment_list),

    path("api/carriers/", api_views.carrier_list),

    path("api/predict/", api_views.predict_shipment),
]