import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="EventFormat",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True)),
                ("description", models.TextField()),
                ("duration_minutes", models.PositiveSmallIntegerField(default=90)),
                ("includes_sound", models.BooleanField(default=False)),
                ("active", models.BooleanField(default=True)),
                ("sort_order", models.PositiveSmallIntegerField(default=0)),
            ],
        ),
        migrations.CreateModel(
            name="EventType",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True)),
                ("description", models.CharField(blank=True, max_length=240)),
                ("active", models.BooleanField(default=True)),
            ],
        ),
        migrations.CreateModel(
            name="SongGenre",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=80, unique=True)),
                ("slug", models.SlugField(unique=True)),
                ("sort_order", models.PositiveSmallIntegerField(default=0)),
            ],
        ),
        migrations.CreateModel(
            name="MediaItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=160)),
                ("kind", models.CharField(choices=[("youtube", "YouTube"), ("vimeo", "Vimeo"), ("image", "Imagem")], default="youtube", max_length=12)),
                ("url", models.URLField()),
                ("thumbnail_url", models.URLField(blank=True)),
                ("active", models.BooleanField(default=True)),
                ("sort_order", models.PositiveSmallIntegerField(default=0)),
            ],
        ),
        migrations.CreateModel(
            name="Testimonial",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("author", models.CharField(max_length=120)),
                ("role", models.CharField(blank=True, max_length=120)),
                ("quote", models.TextField()),
                ("approved", models.BooleanField(default=False, help_text="Publique somente depoimentos reais autorizados.")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name="QuoteRequest",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("whatsapp", models.CharField(max_length=24)),
                ("event_date", models.DateField(blank=True, null=True)),
                ("city_state", models.CharField(max_length=140)),
                ("message", models.TextField(blank=True)),
                ("status", models.CharField(choices=[("new", "Novo"), ("contacted", "Em contato"), ("proposal", "Proposta enviada"), ("won", "Fechado"), ("lost", "Perdido")], default="new", max_length=12)),
                ("consent", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("event_type", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="quotes", to="core.eventtype")),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="Song",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=160)),
                ("artist", models.CharField(blank=True, max_length=160)),
                ("active", models.BooleanField(default=True)),
                ("sort_order", models.PositiveSmallIntegerField(default=0)),
                ("genre", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="songs", to="core.songgenre")),
            ],
            options={"ordering": ["sort_order", "title"]},
        ),
        migrations.CreateModel(
            name="Event",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=160)),
                ("starts_at", models.DateTimeField()),
                ("city_state", models.CharField(max_length=140)),
                ("venue", models.CharField(blank=True, max_length=160)),
                ("status", models.CharField(default="provisional", max_length=30)),
                ("notes", models.TextField(blank=True)),
                ("event_format", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="core.eventformat")),
                ("event_type", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="core.eventtype")),
                ("quote_request", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to="core.quoterequest")),
            ],
        ),
    ]
