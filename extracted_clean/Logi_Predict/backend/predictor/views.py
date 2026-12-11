from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import HttpResponse
import json
import uuid
from datetime import timedelta
from django.contrib import messages
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from predictor.models import BugReport, Carrier, Shipment
from predictor.services.ml_predictor import DelayPredictorService
from predictor.services.weather_service import MockWeatherService





ALLOWED_BUG_SEVERITIES = {"low", "medium", "high", "critical"}



def _ensure_post_only(request, redirect_name="dashboard"):
    if request.method != "POST":
        messages.warning(request, "Direct GET access is not permitted for this action.")
        return redirect(redirect_name)
    return None

def _truncate_safe_text(value, max_len=200):
    if value is None:
        return ""
    text = str(value).strip()
    return text[:max_len]

def _sanitize_bug_severity(raw_severity):
    val = (raw_severity or "medium").strip().lower()
    return val if val in ALLOWED_BUG_SEVERITIES else "medium"

def _validate_shipment_inputs(origin, destination, carrier, distance_km, warehouse_hours, transit_hours):
    if not origin or not destination or not carrier:
        return False, "Please provide origin, destination, and carrier."
    if origin.strip().lower() == destination.strip().lower():
        return False, "Origin and destination cannot be the same."
    if not (1 <= distance_km <= 10000):
        return False, "Distance (km) must be between 1 and 10000."
    if not (0 <= warehouse_hours <= 240):
        return False, "Warehouse hours must be between 0 and 240."
    if not (0.5 <= transit_hours <= 720):
        return False, "Planned transit hours must be between 0.5 and 720."
    return True, ""

def _is_rate_limited(request, scope, limit=12, window_seconds=60):
    ip = (request.META.get("HTTP_X_FORWARDED_FOR") or request.META.get("REMOTE_ADDR") or "unknown").split(",")[0].strip()
    cache_key = f"logi_rl:{scope}:{ip}"
    current = cache.get(cache_key, 0)
    if current >= limit:
        return True
    cache.set(cache_key, current + 1, timeout=window_seconds)
    return False

def dashboard(request):
    metadata = DelayPredictorService.get_metadata()
    carriers = Carrier.objects.all().order_by("name")

    if request.method == "POST" and request.POST.get("action") == "predict_new":
        if _is_rate_limited(request, "predict_new", limit=15, window_seconds=60):
            messages.error(request, "Too many prediction requests. Please wait a moment and try again.")
            return redirect("dashboard")
        origin = (request.POST.get("origin") or "").strip()
        destination = (request.POST.get("destination") or "").strip()
        carrier_name = (request.POST.get("carrier") or "").strip()
        weather_override = (request.POST.get("weather_condition") or "").strip() or None

        if not origin or not destination or not carrier_name:
            messages.error(request, "Origin, destination, and carrier are required.")
            return redirect("dashboard")

        if origin.lower() == destination.lower():
            messages.error(request, "Origin and destination cannot be the same city.")
            return redirect("dashboard")

        try:
            distance_km = float(request.POST.get("distance_km") or 500)
            warehouse_hours = float(request.POST.get("warehouse_processing_hours") or 1.5)
            transit_hours = float(request.POST.get("planned_transit_hours") or 18)
        except (TypeError, ValueError):
            messages.error(request, "Distance, warehouse hours, and transit hours must be valid numbers.")
            return redirect("dashboard")

        if not (1 <= distance_km <= 10000) or not (0 <= warehouse_hours <= 240) or not (0.5 <= transit_hours <= 720):
            messages.error(request, "Numeric shipment inputs are outside valid operational bounds.")
            return redirect("dashboard")

        weather_data = MockWeatherService.get_route_weather(
            destination=destination, override_condition=weather_override
        )
        weather_condition = weather_data["condition"]

        carrier_obj, _ = Carrier.objects.get_or_create(
            name=carrier_name,
            defaults={
                "historical_delay_avg": metadata["carrier_avg_delays"].get(
                    carrier_name, 2.5
                )
            },
        )

        created_dt = timezone.now()
        planned_dt = created_dt + timedelta(hours=transit_hours)

        pred_delay = DelayPredictorService.predict_delay(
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

def privacy_view(request):
    return render(request, "predictor/privacy.html")


def terms_view(request):
    return render(request, "predictor/terms.html")


def bug_report_view(request):
    valid_severities = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
    form_data = {
        "title": "",
        "severity": "MEDIUM",
        "page_url": "",
        "description": "",
        "steps_to_reproduce": "",
        "reporter_email": "",
    }
    if request.method == "POST":
        if _is_rate_limited(request, "bug_report", limit=8, window_seconds=60):
            messages.error(request, "Too many bug report submissions. Please wait a minute before trying again.")
            return redirect("bug_report")
        form_data = {
            "title": (request.POST.get("title") or "").strip(),
            "severity": (request.POST.get("severity") or "MEDIUM").strip().upper(),
            "page_url": (request.POST.get("page_url") or "").strip(),
            "description": (request.POST.get("description") or "").strip(),
            "steps_to_reproduce": (request.POST.get("steps_to_reproduce") or "").strip(),
            "reporter_email": (request.POST.get("reporter_email") or "").strip(),
        }
        if form_data["severity"] not in valid_severities:
            form_data["severity"] = "MEDIUM"

        honeypot = (request.POST.get("website_url") or "").strip()
        email_valid = True
        if form_data["reporter_email"]:
            try:
                validate_email(form_data["reporter_email"])
            except ValidationError:
                email_valid = False

        if honeypot:
            messages.success(request, "Bug report submitted. Thank you for helping improve Logi-Predict.")
            return redirect("bug_report")

        if not form_data["title"] or not form_data["description"]:
            messages.error(request, "Please provide both a title and a description for your bug report.")
        elif not email_valid:
            messages.error(request, "Please enter a valid email address or leave the email field blank.")
        else:
            report = BugReport.objects.create(
                title=form_data["title"],
                severity=form_data["severity"],
                page_url=form_data["page_url"],
                description=form_data["description"],
                steps_to_reproduce=form_data["steps_to_reproduce"],
                reporter_email=form_data["reporter_email"],
            )
            messages.success(request, f"Bug report #{report.id} submitted. Thank you for helping improve Logi-Predict.")
            return redirect("bug_report")

    return render(request, "predictor/bug_report.html", {"form_data": form_data})


def robots_txt_view(request):
    content = "User-agent: *\nDisallow: /admin/\nAllow: /\n"
    return HttpResponse(content, content_type="text/plain; charset=utf-8")


def custom_404_view(request, exception=None):
    return render(request, "predictor/404.html", status=404)