from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def teacher_group(apps, schema_editor):
    apps.get_model('auth', 'Group').objects.using(schema_editor.connection.alias).get_or_create(name='teacher')


class Migration(migrations.Migration):
    dependencies = [('learning', '0001_initial'), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name='KnowledgePost', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('title', models.CharField(max_length=200)),
            ('content', models.TextField(blank=True)),
            ('filename', models.CharField(blank=True, max_length=200)),
            ('attachment', models.BinaryField(blank=True, default=bytes)),
            ('created', models.DateTimeField(auto_now_add=True)),
            ('author', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
        ]),
        migrations.RunPython(teacher_group, migrations.RunPython.noop),
    ]
