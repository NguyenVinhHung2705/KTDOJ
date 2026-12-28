import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("administration", "0002_importitem"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="CrawlJob", fields=[
            ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
            ("start", models.PositiveIntegerField()),
            ("pages", models.PositiveSmallIntegerField()),
            ("limit", models.PositiveSmallIntegerField()),
            ("editorials", models.BooleanField(default=True)),
            ("ai", models.BooleanField(default=False)),
            ("scanned", models.PositiveSmallIntegerField(default=0)),
            ("skipped", models.PositiveIntegerField(default=0)),
            ("state", models.CharField(db_index=True, default="queued", max_length=16)),
            ("error", models.TextField(blank=True)),
            ("created", models.DateTimeField(auto_now_add=True)),
            ("updated", models.DateTimeField(auto_now=True)),
            ("owner", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
        ]),
    ]
