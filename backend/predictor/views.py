import json
import uuid
from datetime import timedelta
from django.contrib import messages
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from predictor.models import Carrier, Shipment
from predictor.services.ml_predictor import DelayPredictorService
from predictor.services.weather_service import MockWeatherService


def dashboard(request):
    metadata = DelayPredictorService.get_metadata()
    carriers = Carrier.objects.all().order_by("name")

    if request.method == "POST" and request.POST.get("action") == "save_distance":
        origin = (request.POST.get("origin") or "").strip()
        destination = (request.POST.get("destination") or "").strip()
        carrier_name = (request.POST.get("carrier") or "").strip()
        warehouse_hours = float(request.POST.get("warehouse_processing_hours") or 1.5)
        transit_hours = float(request.POST.get("planned_transit_hours") or 18)
        weather_override = request.POST.get("weather_condition") or None

        if not carrier_name:
            first_carrier = Carrier.objects.order_by("name").first()
            carrier_name = first_carrier.name if first_carrier else "Standard Carrier"

        weather_data = MockWeatherService.get_route_weather(
            destination=destination, override_condition=weather_override
        )
        weather_condition = weather_data["condition"]

        carrier_obj, _ = Carrier.objects.get_or_create(
            name=carrier_name,
            defaults={
                "historical_delay_avg": metadata.get("carrier_avg_delays", {}).get(
                    carrier_name, 2.5
                )
            },
        )

        created_dt = timezone.now()
        planned_dt = created_dt + timedelta(hours=transit_hours)

        shipment_obj = Shipment.objects.create(
            shipment_id=f"SHP-{uuid.uuid4().hex[:6].upper()}",
            shipment_created_at=created_dt,
            origin=origin,
            destination=destination,
            carrier=carrier_obj,
            distance_km=0.0,
            weather_condition=weather_condition,
            planned_eta=planned_dt,
            warehouse_processing_hours=warehouse_hours,
            historical_carrier_delay_avg=carrier_obj.historical_delay_avg,
            predicted_delay_hours=0.0,
        )

        messages.success(
            request,
            f"Distance saved: {shipment_obj.distance_km:.0f} km for {origin} -> {destination} ({shipment_obj.shipment_id})"
        )
        return redirect("dashboard")

    if request.method == "POST" and request.POST.get("action") in {"predict_new", "save_new"}:
        action_type = request.POST.get("action")
        origin = (request.POST.get("origin") or "").strip()
        destination = (request.POST.get("destination") or "").strip()
        carrier_name = (request.POST.get("carrier") or "").strip()
        distance_km = float(request.POST.get("distance_km") or 500)
        warehouse_hours = float(request.POST.get("warehouse_processing_hours") or 1.5)
        transit_hours = float(request.POST.get("planned_transit_hours") or 18)
        weather_override = request.POST.get("weather_condition") or None

        if not carrier_name:
            first_carrier = Carrier.objects.order_by("name").first()
            carrier_name = first_carrier.name if first_carrier else "Standard Carrier"

        weather_data = MockWeatherService.get_route_weather(
            destination=destination, override_condition=weather_override
        )
        weather_condition = weather_data["condition"]

        carrier_obj, _ = Carrier.objects.get_or_create(
            name=carrier_name,
            defaults={
                "historical_delay_avg": metadata.get("carrier_avg_delays", {}).get(
                    carrier_name, 2.5
                )
            },
        )

        created_dt = timezone.now()
        planned_dt = created_dt + timedelta(hours=transit_hours)

        if action_type == "predict_new":
            pred_delay = float(
                DelayPredictorService.predict_delay(
                    origin=origin,
                    destination=destination,
                    carrier=carrier_obj.name,
                    weather_condition=weather_condition,
                    distance_km=distance_km,
                    warehouse_processing_hours=warehouse_hours,
                    historical_carrier_delay_avg=carrier_obj.historical_delay_avg,
                    shipment_created_at=created_dt.isoformat(),
                    planned_eta=planned_dt.isoformat(),
                )
            )
        else:
            pred_delay = 0.0

        new_shipment = Shipment.objects.create(
            shipment_id=f"SHP-{uuid.uuid4().hex[:6].upper()}",
            shipment_created_at=created_dt,
            origin=origin,
            destination=destination,
            carrier=carrier_obj,
            distance_km=distance_km,
            weather_condition=weather_condition,
            planned_eta=planned_dt,
            warehouse_processing_hours=warehouse_hours,
            historical_carrier_delay_avg=carrier_obj.historical_delay_avg,
            predicted_delay_hours=pred_delay,
        )

        if action_type == "predict_new":
            messages.success(
                request,
                f"Shipment: {new_shipment.shipment_id} | "
                f"Weather: {weather_condition} | "
                f"Predicted Delay: {pred_delay:.2f} hours | "
                f"Predicted ETA: "
                f"{timezone.localtime(new_shipment.predicted_eta):%d-%m-%Y %H:%M} | "
                f"Delivery Status: {new_shipment.delivery_status} | "
                f"Risk: {new_shipment.get_risk_level_display()}"
            )
        else:
            messages.success(
                request,
                f"Saved Shipment: {new_shipment.shipment_id} | "
                f"Route: {new_shipment.origin} -> {new_shipment.destination} "
                f"({new_shipment.distance_km:.0f} km) | "
                f"Carrier: {carrier_obj.name}"
            )
        return redirect("dashboard")


    risk_filter = request.GET.get("risk", "ALL")
    search_query = request.GET.get("q", "").strip()

    shipments = Shipment.objects.select_related("carrier").all()
    if risk_filter in {"AT_RISK", "WATCH", "ON_TIME"}:
        shipments = shipments.filter(risk_level=risk_filter)
    if search_query:
        shipments = shipments.filter(
            Q(shipment_id__icontains=search_query)
            | Q(origin__icontains=search_query)
            | Q(destination__icontains=search_query)
            | Q(carrier__name__icontains=search_query)
        )

    all_shipments = Shipment.objects.all()
    total_count = all_shipments.count()
    at_risk_count = all_shipments.filter(risk_level="AT_RISK").count()
    watch_count = all_shipments.filter(risk_level="WATCH").count()
    rerouted_count = all_shipments.filter(status="REROUTED").count()
    avg_delay = (
        all_shipments.aggregate(avg=Avg("predicted_delay_hours"))["avg"] or 0.0
    )

    # Chart Data 1: Average Predicted Delay by Weather Condition
    weather_stats = (
        all_shipments.values("weather_condition")
        .annotate(avg_delay=Avg("predicted_delay_hours"), count=Count("id"))
        .order_by("-avg_delay")
    )
    weather_labels = [w["weather_condition"] for w in weather_stats]
    weather_values = [round(w["avg_delay"], 2) for w in weather_stats]

    # Chart Data 2: Average Predicted Delay by Carrier
    carrier_stats = (
        all_shipments.values("carrier__name")
        .annotate(avg_delay=Avg("predicted_delay_hours"))
        .order_by("-avg_delay")
    )
    carrier_labels = [c["carrier__name"] for c in carrier_stats]
    carrier_values = [round(c["avg_delay"], 2) for c in carrier_stats]

    context = {
        "shipments": shipments[:50],
        "total_count": total_count,
        "at_risk_count": at_risk_count,
        "watch_count": watch_count,
        "rerouted_count": rerouted_count,
        "avg_delay": round(avg_delay, 2),
        "risk_filter": risk_filter,
        "search_query": search_query,
        "origins": metadata.get("origins", []),
        "destinations": metadata.get("destinations", []),
        "carriers": carriers,
        "weather_conditions": metadata.get("weather_conditions", []),
        "model_metrics": metadata.get("metrics", {}),
        "weather_labels_json": json.dumps(weather_labels),
        "weather_values_json": json.dumps(weather_values),
        "carrier_labels_json": json.dumps(carrier_labels),
        "carrier_values_json": json.dumps(carrier_values),
    }
    return render(request, "predictor/dashboard.html", context)


def reroute_shipment(request, pk):
    if request.method == "POST":
        shipment = get_object_or_404(Shipment, pk=pk)
        shipment.status = "REROUTED"
        shipment.reroute_notes = (
            f"Priority bypass corridor assigned at {timezone.now().strftime('%H:%M UTC')} "
            f"due to {shipment.predicted_delay_hours}h predicted delay ({shipment.weather_condition})."
        )
        shipment.save()
        messages.info(
            request,
            f"Truck for {shipment.shipment_id} ({shipment.origin} -> {shipment.destination}) marked as REROUTED.",
        )
    return redirect("dashboard")

from django.http import JsonResponse

def health_check(request):
    return JsonResponse({"status": "ok"})


from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from predictor.models import BugReport

_RATE_LIMIT_BUCKETS = {}


def _is_rate_limited(request, key_prefix="bug", limit=8, window_seconds=60):
    import time
    ip = (request.META.get("HTTP_X_FORWARDED_FOR") or request.META.get("REMOTE_ADDR") or "unknown").split(",")[0].strip()
    bucket_key = f"{key_prefix}:{ip}"
    now = time.time()
    timestamps = [t for t in _RATE_LIMIT_BUCKETS.get(bucket_key, []) if now - t < window_seconds]
    if len(timestamps) >= limit:
        _RATE_LIMIT_BUCKETS[bucket_key] = timestamps
        return True
    timestamps.append(now)
    _RATE_LIMIT_BUCKETS[bucket_key] = timestamps
    return False


def privacy_view(request):
    return render(request, "predictor/privacy.html")


def terms_view(request):
    return render(request, "predictor/terms.html")


def bug_report_view(request):
    if request.method == "POST":
        if (request.POST.get("website_url") or "").strip():
            messages.success(request, "Bug report received.")
            return redirect("bug_report")
        if _is_rate_limited(request, key_prefix="bug_report", limit=8, window_seconds=60):
            messages.error(request, "Too many requests. Please wait a minute and try again.")
            return redirect("bug_report")

        section = (request.POST.get("section") or "+ New shipment").strip()[:100]
        reporter_email = (request.POST.get("reporter_email") or "").strip()[:150]
        summary = (request.POST.get("summary") or "").strip()[:200]
        steps = (request.POST.get("steps_to_reproduce") or "").strip()[:2000]

        if reporter_email:
            try:
                validate_email(reporter_email)
            except ValidationError:
                messages.error(request, "Please enter a valid email address or leave it blank.")
                return render(request, "predictor/bug_report.html")

        if not summary or not steps:
            messages.error(request, "Please provide both an issue summary and details.")
            return render(request, "predictor/bug_report.html")

        BugReport.objects.create(
            section=section,
            reporter_email=reporter_email,
            summary=summary,
            steps_to_reproduce=steps,
        )
        messages.success(request, "Bug report saved successfully.")
        return redirect("bug_report")

    return render(request, "predictor/bug_report.html")


def robots_txt_view(request):
    sitemap_url = request.build_absolute_uri("/sitemap.xml")
    content = f"User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: {sitemap_url}\n"
    return HttpResponse(content, content_type="text/plain; charset=utf-8")


def custom_404_view(request, exception):
    return render(request, "predictor/404.html", status=404)
