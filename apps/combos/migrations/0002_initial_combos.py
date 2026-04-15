"""
Data migration to create initial combos.
"""
from django.db import migrations


def create_initial_combos(apps, schema_editor):
    Combo = apps.get_model('combos', 'Combo')
    
    combos_data = [
        ('Combo Básico', 'Productos básicos de alimentación'),
        ('Combo Familiar', 'Productos para familia de 4 personas'),
        ('Combo Premium', 'Productos premium variados'),
        ('Combo Navideño', 'Productos especiales para navidad'),
    ]
    
    for nombre, descripcion in combos_data:
        Combo.objects.create(nombre=nombre, descripcion=descripcion)


def reverse_combos(apps, schema_editor):
    Combo = apps.get_model('combos', 'Combo')
    Combo.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('combos', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_initial_combos, reverse_combos),
    ]
