from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("administration", "0003_crawljob"), ("problems", "0004_resource_limits")]
    operations = [
        migrations.CreateModel(name="AutoSource", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("provider", models.CharField("Nguồn", max_length=24, unique=True, choices=[
                ("vnoj", "VNOJ"), ("cf", "Codeforces"), ("cses", "CSES"),
                ("yosupo", "Library Checker"), ("icpc", "ICPC Nhật Bản")])),
            ("codes", models.TextField("Mã bài được phép", help_text=(
                "Các mã gốc cách nhau bằng khoảng trắng, ví dụ vsteps qbmax hoặc 4A. "
                "Nhập * chỉ khi có quyền với toàn bộ nguồn."))),
            ("enabled", models.BooleanField("Cho phép thu thập, gửi AI và công khai trên KTDOJ", default=False)),
        ]),
        migrations.AddField("crawljob", "automatic", models.BooleanField(default=False)),
        migrations.AddField("crawljob", "mode", models.CharField(max_length=12, default="scan")),
        migrations.AddField("importitem", "auto_job", models.ForeignKey(
            "administration.crawljob", null=True, on_delete=models.PROTECT)),
        migrations.AddField("importitem", "automation", models.JSONField(default=dict)),
    ]
