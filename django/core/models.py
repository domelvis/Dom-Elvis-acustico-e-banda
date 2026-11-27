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
    def __str__(self): return self.name

class EventType(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=240, blank=True)
    active = models.BooleanField(default=True)
    def __str__(self): return self.name

class SongGenre(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    def __str__(self): return self.name

class Song(models.Model):
    title = models.CharField(max_length=160)
    artist = models.CharField(max_length=160, blank=True)
    genre = models.ForeignKey(SongGenre, on_delete=models.PROTECT, related_name="songs")
    active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    class Meta:
        ordering = ["sort_order", "title"]
    def __str__(self): return f"{self.title} — {self.artist}" if self.artist else self.title

class MediaItem(models.Model):
    class Kind(models.TextChoices):
        YOUTUBE = "youtube", "YouTube"
        VIMEO = "vimeo", "Vimeo"
        IMAGE = "image", "Imagem"
    title = models.CharField(max_length=160)
    kind = models.CharField(max_length=12, choices=Kind.choices, default=Kind.YOUTUBE)
    url = models.URLField()
    thumbnail_url = models.URLField(blank=True)
    active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    def __str__(self): return self.title

class Testimonial(models.Model):
    author = models.CharField(max_length=120)
    role = models.CharField(max_length=120, blank=True)
    quote = models.TextField()
    approved = models.BooleanField(default=False, help_text="Publique somente depoimentos reais autorizados.")
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.author

class QuoteRequest(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Novo"
        CONTACTED = "contacted", "Em contato"
        PROPOSAL = "proposal", "Proposta enviada"
        WON = "won", "Fechado"
        LOST = "lost", "Perdido"
    name = models.CharField(max_length=120)
    whatsapp = models.CharField(max_length=24)
    event_type = models.ForeignKey(EventType, on_delete=models.PROTECT, related_name="quotes")
    event_date = models.DateField(null=True, blank=True)
    city_state = models.CharField(max_length=140)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.NEW)
    consent = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    class Meta:
        ordering = ["-created_at"]
    def __str__(self): return f"{self.name} — {self.event_type}"

class Event(models.Model):
    title = models.CharField(max_length=160)
    event_type = models.ForeignKey(EventType, on_delete=models.PROTECT)
    event_format = models.ForeignKey(EventFormat, on_delete=models.PROTECT)
    starts_at = models.DateTimeField()
    city_state = models.CharField(max_length=140)
    venue = models.CharField(max_length=160, blank=True)
    status = models.CharField(max_length=30, default="provisional")
    notes = models.TextField(blank=True)
    quote_request = models.ForeignKey(QuoteRequest, null=True, blank=True, on_delete=models.SET_NULL)
    def __str__(self): return f"{self.title} — {self.starts_at:%d/%m/%Y}"
