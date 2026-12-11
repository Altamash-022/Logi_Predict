
from django.urls import path
from . import views
from . import api_views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path("reroute/<int:pk>/",
         views.reroute_shipment,
         name="reroute_shipment"),

    path("api/health/", api_views.health_check),

    path("api/shipments/", api_views.shipment_list),

    path("api/carriers/", api_views.carrier_list),

    path("api/predict/", api_views.predict_shipment),
]
