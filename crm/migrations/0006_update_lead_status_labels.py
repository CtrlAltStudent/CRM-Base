from django.db import migrations


def update_lead_status_labels(apps, schema_editor):
    LeadStatus = apps.get_model("crm", "LeadStatus")

    updates = [
        ("new", "Nowy lead"),
        ("qualified", "Potencjal sprzedazowy"),
        ("won", "Sukces - zakonczony sprzedaza"),
        ("lost", "Utracony lead"),
        ("future_potential", "Potencjal na przyszlosc"),
    ]
    for code, label in updates:
        LeadStatus.objects.update_or_create(code=code, defaults={"label": label})


def rollback_lead_status_labels(apps, schema_editor):
    LeadStatus = apps.get_model("crm", "LeadStatus")

    old = [
        ("new", "Nowy"),
        ("qualified", "Zakwalifikowany"),
        ("won", "Wygrany"),
        ("lost", "Przegrany"),
    ]
    for code, label in old:
        LeadStatus.objects.update_or_create(code=code, defaults={"label": label})
    LeadStatus.objects.filter(code="future_potential").delete()


class Migration(migrations.Migration):
    dependencies = [("crm", "0005_security_roles")]
    operations = [migrations.RunPython(update_lead_status_labels, rollback_lead_status_labels)]
