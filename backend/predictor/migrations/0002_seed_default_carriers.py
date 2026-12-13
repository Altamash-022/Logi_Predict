from django.db import migrations


DEFAULT_CARRIERS = [
    {"name": "BlueDart Express", "historical_delay_avg": 1.2, "reliability_score": 94.5},
    {"name": "Delhivery", "historical_delay_avg": 1.8, "reliability_score": 91.0},
    {"name": "DTDC Logistics", "historical_delay_avg": 2.4, "reliability_score": 88.5},
    {"name": "Safexpress", "historical_delay_avg": 1.5, "reliability_score": 93.0},
]


def seed_carriers(apps, schema_editor):
    Carrier = apps.get_model("predictor", "Carrier")
    for item in DEFAULT_CARRIERS:
        Carrier.objects.get_or_create(
            name=item["name"],
            defaults={
                "historical_delay_avg": item["historical_delay_avg"],
                "reliability_score": item["reliability_score"],
            },
        )


def unseed_carriers(apps, schema_editor):
    Carrier = apps.get_model("predictor", "Carrier")
    Carrier.objects.filter(name__in=[c["name"] for c in DEFAULT_CARRIERS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("predictor", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_carriers, reverse_code=unseed_carriers),
    ]
