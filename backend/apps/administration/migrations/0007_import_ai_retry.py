from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("administration", "0006_import_ai_catalog")]
    operations = [
        migrations.AddField("importitem", "ai_progress", models.JSONField(default=dict)),
        migrations.AddField("importitem", "ai_retry_at", models.DateTimeField(null=True)),
    ]
