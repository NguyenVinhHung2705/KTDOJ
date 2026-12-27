from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("submissions", "0002_run_started_station_cpp17_station_per_minute_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="run", name="completed_cases",
            field=models.PositiveIntegerField(null=True, editable=False),
        ),
        migrations.AddField(
            model_name="run", name="total_cases",
            field=models.PositiveIntegerField(null=True, editable=False),
        ),
    ]
