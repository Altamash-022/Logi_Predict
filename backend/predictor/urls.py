
from django.urls import path
from . import views
from predictor.views import privacy_view, terms_view, bug_report_view, robots_txt_view
from . import api_views

urlpatterns = [
    path("privacy/", privacy_view, name="privacy"),
    path("terms/", terms_view, name="terms"),
    path("bug-report/", bug_report_view, name="bug_report"),
    path("robots.txt", robots_txt_view, name="robots_txt"),
    path("", views.dashboard, name="dashboard"),

    path("reroute/<int:pk>/",
         views.reroute_shipment,
         name="reroute_shipment"),

    path("api/health/", api_views.health_check),

    path("api/shipments/", api_views.shipment_list),

    path("api/carriers/", api_views.carrier_list),

    path("api/predict/", api_views.predict_shipment),
]
