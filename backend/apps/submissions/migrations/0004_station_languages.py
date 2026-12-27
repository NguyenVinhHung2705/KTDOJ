from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("submissions", "0003_run_case_progress")]

    operations = [
        migrations.AddField(
            model_name="station", name=name,
            field=models.BooleanField(default=True, verbose_name=label),
        )
        for name, label in (
            ("c11", "C11 (GCC 12)"), ("java", "Java 17"),
            ("rust", "Rust 2021"), ("pascal", "Pascal (Free Pascal)"),
        )
    ] + [
        migrations.AddField(
            model_name="station", name="runtimes",
            field=models.JSONField(null=True, editable=False, verbose_name="Ngôn ngữ đã kiểm tra"),
        ),
    ]
