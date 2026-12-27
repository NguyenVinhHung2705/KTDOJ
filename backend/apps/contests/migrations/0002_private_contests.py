import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("contests", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="contest", name="owner",
            field=models.ForeignKey(editable=False, null=True, on_delete=django.db.models.deletion.PROTECT,
                                    related_name="private_contests", to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name="contest", name="invite_code",
            field=models.CharField(editable=False, max_length=64, null=True, unique=True),
        ),
        migrations.AddField(
            model_name="contest", name="problem_order", field=models.JSONField(default=list, editable=False),
        ),
        migrations.AddConstraint(
            model_name="contest",
            constraint=models.CheckConstraint(
                condition=models.Q(owner__isnull=True) | models.Q(rated=False, team_mode=False, allow_virtual=False),
                name="private_contest_individual_unrated",
            ),
        ),
    ]
