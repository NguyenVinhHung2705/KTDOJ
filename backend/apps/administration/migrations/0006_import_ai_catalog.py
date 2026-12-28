from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("administration", "0005_import_ai_config")]
    operations = [
        migrations.AddField("importaiconfig", "catalog", models.JSONField(default=dict)),
        migrations.AddField("importaiconfig", "sync_due", models.DateTimeField(null=True)),
        migrations.CreateModel(name="ImportAIUsage", fields=[
            ("model", models.CharField(max_length=120, primary_key=True, serialize=False)),
            ("day", models.DateField(null=True)),
            ("attempts", models.PositiveIntegerField(default=0)),
            ("rpd", models.PositiveIntegerField(null=True)),
            ("external", models.PositiveIntegerField(default=0)),
            ("result", models.CharField(blank=True, max_length=16)),
            ("checked", models.DateTimeField(null=True)),
            ("retry_at", models.DateTimeField(null=True)),
        ]),
    ]
