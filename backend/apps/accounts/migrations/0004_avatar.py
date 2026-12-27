import uuid

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0003_pendingregistration_registrationwindow"),
    ]

    operations = [
        migrations.CreateModel(
            name="Avatar",
            fields=[
                ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, primary_key=True, serialize=False, to=settings.AUTH_USER_MODEL)),
                ("version", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("image", models.BinaryField()),
            ],
        ),
    ]
