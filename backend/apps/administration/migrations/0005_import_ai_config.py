from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("administration", "0004_automatic")]
    operations = [
        migrations.CreateModel(name="ImportAIConfig", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("model", models.CharField(blank=True, max_length=120)),
            ("recent", models.JSONField(default=list)),
            ("daily_limit", models.PositiveIntegerField(null=True)),
            ("day", models.DateField(null=True)),
            ("used", models.PositiveIntegerField(default=0)),
            ("revision", models.PositiveIntegerField(default=0)),
        ]),
        migrations.AddField("crawljob", "ai_model", models.CharField(blank=True, max_length=120)),
        migrations.AddField("importitem", "ai_model", models.CharField(blank=True, max_length=120)),
    ]
