from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("core", "0004_equipment_rental")]

    operations = [
        migrations.AlterField(
            model_name="event",
            name="venue",
            field=models.CharField(blank=True, max_length=160, verbose_name="local"),
        ),
    ]
