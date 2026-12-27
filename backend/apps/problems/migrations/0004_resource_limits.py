from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("problems", "0003_problem_subtasks")]
    operations = [
        migrations.AlterField("problem", "seconds", models.FloatField(
            default=1, validators=[MinValueValidator(0.1), MaxValueValidator(10)])),
        migrations.AlterField("problem", "memory", models.PositiveSmallIntegerField(
            default=256, validators=[MinValueValidator(32), MaxValueValidator(1024)])),
    ]
