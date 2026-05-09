from django.db import migrations


def create_groups(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    for role in ["Sales Rep", "Sales Manager", "Back Office", "Finance", "Admin"]:
        Group.objects.get_or_create(name=role)


def remove_groups(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Group.objects.filter(name__in=["Sales Rep", "Sales Manager", "Back Office", "Finance", "Admin"]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("crm", "0004_performance_indexes"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [migrations.RunPython(create_groups, remove_groups)]
