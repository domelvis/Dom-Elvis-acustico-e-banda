import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("core", "0002_artist_content_and_leads")]

    operations = [
        migrations.AlterField(
            model_name="presskit",
            name="technical_rider",
            field=models.FileField(
                blank=True,
                upload_to="press-kit/",
                validators=[
                    django.core.validators.FileExtensionValidator(
                        allowed_extensions=["pdf"]
                    )
                ],
                verbose_name="rider técnico",
            ),
        ),
    ]
