from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("problems", "0002_collection_problemrevision")]
    operations = [
        migrations.AddField(
            model_name="problem", name="subtasks",
            field=models.BooleanField(default=False, verbose_name="Chấm theo subtask",
                help_text="Mỗi test ẩn cần batch (tên nhóm) và weight (điểm nhóm). Tổng điểm các nhóm phải bằng điểm bài. Ví dụ không tính điểm."),
        ),
    ]
