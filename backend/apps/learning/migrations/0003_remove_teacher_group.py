from django.db import migrations


def remove_teacher_group(apps, schema_editor):
    # Memberships belong to the group. Posts and files belong to their author.
    groups = apps.get_model("auth", "Group").objects.using(schema_editor.connection.alias)
    groups.filter(name__iexact="teacher").delete()


class Migration(migrations.Migration):
    dependencies = [("learning", "0002_knowledgepost")]
    operations = [migrations.RunPython(remove_teacher_group, migrations.RunPython.noop)]
