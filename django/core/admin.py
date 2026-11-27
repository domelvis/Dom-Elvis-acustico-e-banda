from django.contrib import admin
from .models import EventFormat, EventType, SongGenre, Song, MediaItem, Testimonial, QuoteRequest, Event

@admin.register(QuoteRequest)
class QuoteRequestAdmin(admin.ModelAdmin):
    list_display = ("name", "event_type", "event_date", "city_state", "status", "created_at")
    list_filter = ("status", "event_type", "created_at")
    search_fields = ("name", "whatsapp", "city_state")
    readonly_fields = ("created_at",)

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "starts_at", "event_type", "event_format", "city_state", "status")
    list_filter = ("status", "event_type", "event_format")
    date_hierarchy = "starts_at"

for model in [EventFormat, EventType, SongGenre, Song, MediaItem, Testimonial]:
    admin.site.register(model)

admin.site.site_header = "Dom Elvis | Gestão"
admin.site.site_title = "Dom Elvis Admin"
admin.site.index_title = "Painel de produção e eventos"
