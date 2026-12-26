from datetime import timedelta

from django.db import migrations
from django.utils import timezone


def cap_existing_sessions(apps, schema_editor):
    # Existing seven-day cookies must not bypass the new server-side deadline.
    cutoff = timezone.now() + timedelta(seconds=300)
    sessions = apps.get_model("sessions", "Session").objects.using(schema_editor.connection.alias)
    sessions.filter(expire_date__gt=cutoff).update(expire_date=cutoff)


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial"), ("sessions", "0001_initial")]
    operations = [migrations.RunPython(cap_existing_sessions, migrations.RunPython.noop)]
