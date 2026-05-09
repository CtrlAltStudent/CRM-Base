from django.db import migrations


def seed_dictionaries(apps, schema_editor):
    LeadStatus = apps.get_model("crm", "LeadStatus")
    OrderStatus = apps.get_model("crm", "OrderStatus")
    ActivityType = apps.get_model("crm", "ActivityType")

    for code, label in [
        ("new", "Nowy lead"),
        ("qualified", "Potencjal sprzedazowy"),
        ("won", "Sukces - zakonczony sprzedaza"),
        ("lost", "Utracony lead"),
        ("future_potential", "Potencjal na przyszlosc"),
    ]:
        LeadStatus.objects.get_or_create(code=code, defaults={"label": label})

    for code, label in [
        ("draft", "Robocze"),
        ("confirmed", "Potwierdzone"),
        ("completed", "Zrealizowane"),
        ("cancelled", "Anulowane"),
    ]:
        OrderStatus.objects.get_or_create(code=code, defaults={"label": label})

    for code, label in [
        ("call", "Telefon"),
        ("meeting", "Spotkanie"),
        ("email", "Email"),
        ("task", "Zadanie"),
    ]:
        ActivityType.objects.get_or_create(code=code, defaults={"label": label})


def unseed_dictionaries(apps, schema_editor):
    apps.get_model("crm", "LeadStatus").objects.all().delete()
    apps.get_model("crm", "OrderStatus").objects.all().delete()
    apps.get_model("crm", "ActivityType").objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [("crm", "0001_initial")]

    operations = [migrations.RunPython(seed_dictionaries, unseed_dictionaries)]
