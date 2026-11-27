from urllib.parse import parse_qs, urlparse

from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class EventFormat(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    duration_minutes = models.PositiveSmallIntegerField(default=90)
    includes_sound = models.BooleanField(default=False)
    active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "formato de show"
        verbose_name_plural = "formatos de show"

    def __str__(self):
        return self.name


class EventType(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=500, blank=True)
    active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "tipo de evento"
        verbose_name_plural = "tipos de evento"

    def __str__(self):
        return self.name


class SongGenre(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "estilo musical"
        verbose_name_plural = "estilos musicais"

    def __str__(self):
        return self.name


class Song(models.Model):
    class Language(models.TextChoices):
        NATIONAL = "national", "Nacional"
        INTERNATIONAL = "international", "Internacional"

    title = models.CharField("música", max_length=160)
    artist = models.CharField("artista original", max_length=160, blank=True)
    genre = models.ForeignKey(
        SongGenre, on_delete=models.PROTECT, related_name="songs"
    )
    language = models.CharField(
        "origem", max_length=15, choices=Language.choices, default=Language.INTERNATIONAL
    )
    featured = models.BooleanField("destaque", default=False)
    active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["-featured", "sort_order", "title"]
        verbose_name = "música do repertório"
        verbose_name_plural = "repertório / setlist"

    def __str__(self):
        return f"{self.title} — {self.artist}" if self.artist else self.title


class MediaItem(models.Model):
    class Kind(models.TextChoices):
        YOUTUBE = "youtube", "YouTube"
        VIMEO = "vimeo", "Vimeo"
        IMAGE = "image", "Foto"

    title = models.CharField(max_length=160)
    kind = models.CharField(max_length=12, choices=Kind.choices, default=Kind.YOUTUBE)
    url = models.URLField("URL do vídeo ou imagem")
    thumbnail_url = models.URLField("URL da miniatura", blank=True)
    caption = models.CharField(max_length=240, blank=True)
    active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "title"]
        verbose_name = "item de mídia"
        verbose_name_plural = "galeria de mídia"

    def __str__(self):
        return self.title

    @property
    def embed_url(self):
        """Return a provider-specific embed URL, never an arbitrary iframe URL."""
        parsed = urlparse(self.url)
        host = (parsed.hostname or "").lower()
        if self.kind == self.Kind.YOUTUBE and host in {
            "youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be",
        }:
            video_id = (
                parsed.path.strip("/").split("/")[-1]
                if host == "youtu.be"
                else parse_qs(parsed.query).get("v", [""])[0]
            )
            if host != "youtu.be" and parsed.path.startswith("/embed/"):
                video_id = parsed.path.split("/embed/", 1)[1].split("/", 1)[0]
            if video_id and video_id.replace("-", "").replace("_", "").isalnum():
                return f"https://www.youtube-nocookie.com/embed/{video_id}"
        if self.kind == self.Kind.VIMEO and host in {"vimeo.com", "www.vimeo.com"}:
            video_id = parsed.path.strip("/").split("/")[-1]
            if video_id.isdigit():
                return f"https://player.vimeo.com/video/{video_id}"
        return ""


class PressKit(models.Model):
    title = models.CharField(max_length=120, default="Press Kit")
    official_release = models.TextField("release oficial", blank=True)
    technical_rider = models.FileField(
        "rider técnico",
        upload_to="press-kit/",
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
    )
    active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "press kit"
        verbose_name_plural = "press kit"

    def __str__(self):
        return self.title


class Equipment(models.Model):
    class Category(models.TextChoices):
        SPEAKERS = "speakers", "Caixas de som"
        MIXERS = "mixers", "Mesas de som"
        MICROPHONES = "microphones", "Microfones"
        CABLES = "cables", "Cabos e conexões"
        AMPLIFIERS = "amplifiers", "Amplificadores"
        GUITARS = "guitars", "Violões"

    name = models.CharField("equipamento", max_length=160)
    category = models.CharField("categoria", max_length=20, choices=Category.choices)
    brand = models.CharField("marca", max_length=80, blank=True)
    description = models.CharField("descrição", max_length=300, blank=True)
    active = models.BooleanField("disponível para locação", default=True)
    sort_order = models.PositiveSmallIntegerField("ordem", default=0)

    class Meta:
        ordering = ["category", "sort_order", "name"]
        verbose_name = "equipamento para locação"
        verbose_name_plural = "equipamentos para locação"

    def __str__(self):
        return self.name


class Testimonial(models.Model):
    author = models.CharField(max_length=120)
    role = models.CharField(max_length=120, blank=True)
    quote = models.TextField()
    approved = models.BooleanField(
        default=False, help_text="Publique somente depoimentos reais autorizados."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "depoimento"
        verbose_name_plural = "depoimentos"

    def __str__(self):
        return self.author


class QuoteRequest(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Novo"
        CONTACTED = "contacted", "Em contato"
        PROPOSAL = "proposal", "Proposta enviada"
        WON = "won", "Fechado"
        LOST = "lost", "Perdido"

    name = models.CharField(max_length=120)
    whatsapp = models.CharField("WhatsApp / telefone", max_length=24)
    email = models.EmailField(blank=True)
    event_type = models.ForeignKey(
        EventType, on_delete=models.PROTECT, related_name="quotes"
    )
    event_date = models.DateField(null=True, blank=True)
    city_state = models.CharField("cidade / estado", max_length=140)
    audience_estimate = models.PositiveIntegerField(
        "público estimado", null=True, blank=True
    )
    message = models.TextField(blank=True)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.NEW
    )
    consent = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "solicitação de orçamento"
        verbose_name_plural = "solicitações de orçamento"

    def __str__(self):
        return f"{self.name} — {self.event_type}"


class Event(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Confirmado"
        TICKETS = "tickets", "Ingressos"
        PRIVATE = "private", "Privado"

    title = models.CharField(max_length=160)
    event_type = models.ForeignKey(EventType, on_delete=models.PROTECT)
    event_format = models.ForeignKey(EventFormat, on_delete=models.PROTECT)
    starts_at = models.DateTimeField("data e horário")
    city_state = models.CharField("cidade / estado", max_length=140)
    venue = models.CharField("local", max_length=160, blank=True)
    status = models.CharField(
        max_length=30, choices=Status.choices, default=Status.CONFIRMED
    )
    link_url = models.URLField("link de ingresso ou mapa", blank=True)
    notes = models.TextField(blank=True)
    quote_request = models.ForeignKey(
        QuoteRequest, null=True, blank=True, on_delete=models.SET_NULL
    )

    class Meta:
        ordering = ["starts_at"]
        verbose_name = "show / evento"
        verbose_name_plural = "agenda de shows"

    def __str__(self):
        return f"{self.title} — {self.starts_at:%d/%m/%Y}"
