import django.db.models.deletion
from django.db import migrations, models


def normalize_existing_event_statuses(apps, schema_editor):
    Event = apps.get_model("core", "Event")
    Event.objects.filter(status="provisional").update(status="private")


def seed_artist_content(apps, schema_editor):
    EventType = apps.get_model("core", "EventType")
    EventFormat = apps.get_model("core", "EventFormat")
    SongGenre = apps.get_model("core", "SongGenre")

    event_types = [
        ("Corporativo", "Recepção, convenções e celebrações de marca com repertório e volume alinhados ao ambiente."),
        ("Cultural / Prefeituras", "Apresentações culturais com alinhamento de produção, documentação e necessidades técnicas."),
        ("Motoclubes / Encontros", "Rock, blues e clássicos em encontros de estrada, festivais e celebrações de motoclubes."),
        ("Privado / Casamento", "Música ao vivo personalizada para casamentos, aniversários e celebrações especiais."),
    ]
    for order, (name, description) in enumerate(event_types):
        EventType.objects.get_or_create(
            name=name,
            defaults={"description": description, "sort_order": order},
        )

    formats = [
        ("Acústico Solo", "Voz e violão em uma apresentação próxima, elegante e versátil.", 90),
        ("Banda Completa", "Formação de palco com dinâmica e energia para grandes momentos.", 90),
    ]
    for order, (name, description, duration) in enumerate(formats):
        EventFormat.objects.get_or_create(
            name=name,
            defaults={
                "description": description,
                "duration_minutes": duration,
                "includes_sound": False,
                "sort_order": order,
            },
        )

    genres = [
        ("Rock Clássico", "rock-classico"),
        ("Pop Rock", "pop-rock"),
        ("MPB", "mpb"),
        ("Blues", "blues"),
    ]
    for order, (name, slug) in enumerate(genres):
        if (
            not SongGenre.objects.filter(name=name).exists()
            and not SongGenre.objects.filter(slug=slug).exists()
        ):
            SongGenre.objects.create(name=name, slug=slug, sort_order=order)


class Migration(migrations.Migration):
    dependencies = [("core", "0001_initial")]

    operations = [
        migrations.AlterModelOptions(
            name="event",
            options={"ordering": ["starts_at"], "verbose_name": "show / evento", "verbose_name_plural": "agenda de shows"},
        ),
        migrations.AlterModelOptions(
            name="eventformat",
            options={"ordering": ["sort_order", "name"], "verbose_name": "formato de show", "verbose_name_plural": "formatos de show"},
        ),
        migrations.AlterModelOptions(
            name="eventtype",
            options={"ordering": ["sort_order", "name"], "verbose_name": "tipo de evento", "verbose_name_plural": "tipos de evento"},
        ),
        migrations.AlterModelOptions(
            name="quoterequest",
            options={"ordering": ["-created_at"], "verbose_name": "solicitação de orçamento", "verbose_name_plural": "solicitações de orçamento"},
        ),
        migrations.AlterModelOptions(
            name="mediaitem",
            options={"ordering": ["sort_order", "title"], "verbose_name": "item de mídia", "verbose_name_plural": "galeria de mídia"},
        ),
        migrations.AlterModelOptions(
            name="song",
            options={"ordering": ["-featured", "sort_order", "title"], "verbose_name": "música do repertório", "verbose_name_plural": "repertório / setlist"},
        ),
        migrations.AlterModelOptions(
            name="songgenre",
            options={"ordering": ["sort_order", "name"], "verbose_name": "estilo musical", "verbose_name_plural": "estilos musicais"},
        ),
        migrations.AlterModelOptions(
            name="testimonial",
            options={"ordering": ["-created_at"], "verbose_name": "depoimento", "verbose_name_plural": "depoimentos"},
        ),
        migrations.AlterField(
            model_name="event",
            name="city_state",
            field=models.CharField("cidade / estado", max_length=140),
        ),
        migrations.AlterField(
            model_name="event",
            name="starts_at",
            field=models.DateTimeField("data e horário"),
        ),
        migrations.AlterField(
            model_name="event",
            name="status",
            field=models.CharField(choices=[("confirmed", "Confirmado"), ("tickets", "Ingressos"), ("private", "Privado")], default="confirmed", max_length=30),
        ),
        migrations.RunPython(
            normalize_existing_event_statuses, migrations.RunPython.noop
        ),
        migrations.AddField(
            model_name="event",
            name="link_url",
            field=models.URLField(blank=True, verbose_name="link de ingresso ou mapa"),
        ),
        migrations.AlterField(
            model_name="eventtype",
            name="description",
            field=models.CharField(blank=True, max_length=500),
        ),
        migrations.AddField(
            model_name="eventtype",
            name="sort_order",
            field=models.PositiveSmallIntegerField(default=0),
        ),
        migrations.AlterField(
            model_name="mediaitem",
            name="thumbnail_url",
            field=models.URLField(blank=True, verbose_name="URL da miniatura"),
        ),
        migrations.AlterField(
            model_name="mediaitem",
            name="kind",
            field=models.CharField(choices=[("youtube", "YouTube"), ("vimeo", "Vimeo"), ("image", "Foto")], default="youtube", max_length=12),
        ),
        migrations.AlterField(
            model_name="mediaitem",
            name="url",
            field=models.URLField(verbose_name="URL do vídeo ou imagem"),
        ),
        migrations.AddField(
            model_name="mediaitem",
            name="caption",
            field=models.CharField(blank=True, max_length=240),
        ),
        migrations.AlterField(
            model_name="quoterequest",
            name="city_state",
            field=models.CharField("cidade / estado", max_length=140),
        ),
        migrations.AlterField(
            model_name="quoterequest",
            name="whatsapp",
            field=models.CharField("WhatsApp / telefone", max_length=24),
        ),
        migrations.AddField(
            model_name="quoterequest",
            name="email",
            field=models.EmailField(blank=True, max_length=254),
        ),
        migrations.AddField(
            model_name="quoterequest",
            name="audience_estimate",
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name="público estimado"),
        ),
        migrations.AlterField(
            model_name="song",
            name="title",
            field=models.CharField("música", max_length=160),
        ),
        migrations.AlterField(
            model_name="song",
            name="artist",
            field=models.CharField("artista original", blank=True, max_length=160),
        ),
        migrations.AddField(
            model_name="song",
            name="featured",
            field=models.BooleanField(default=False, verbose_name="destaque"),
        ),
        migrations.AddField(
            model_name="song",
            name="language",
            field=models.CharField(choices=[("national", "Nacional"), ("international", "Internacional")], default="international", max_length=15, verbose_name="origem"),
        ),
        migrations.CreateModel(
            name="PressKit",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(default="Press Kit", max_length=120)),
                ("official_release", models.TextField(blank=True, verbose_name="release oficial")),
                ("technical_rider", models.FileField(blank=True, upload_to="press-kit/", verbose_name="rider técnico")),
                ("active", models.BooleanField(default=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"verbose_name": "press kit", "verbose_name_plural": "press kit"},
        ),
        migrations.RunPython(seed_artist_content, migrations.RunPython.noop),
    ]
