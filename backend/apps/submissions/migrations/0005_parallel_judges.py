from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("submissions", "0004_station_languages")]

    operations = [
        migrations.AddField(
            model_name="run", name="machine", field=models.CharField(blank=True, default="", max_length=50),
        ),
        migrations.CreateModel(
            name="JudgeWorker",
            fields=[
                ("name", models.CharField(max_length=50, primary_key=True, serialize=False)),
                ("last_seen", models.DateTimeField()),
                ("runtimes", models.JSONField(default=list)),
            ],
        ),
        migrations.AddIndex(
            model_name="run",
            index=models.Index(fields=["id"], condition=models.Q(state="QU"), name="run_queue_fifo"),
        ),
        migrations.AddIndex(
            model_name="run",
            index=models.Index(fields=["expires"], condition=models.Q(state__in=["P", "G"]), name="run_live_expiry"),
        ),
    ]
