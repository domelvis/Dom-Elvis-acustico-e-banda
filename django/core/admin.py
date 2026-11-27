from django.contrib import admin

from .models import (
    Equipment, Event, EventFormat, EventType, MediaItem, PressKit, QuoteRequest, Song,
    SongGenre, Testimonial,
)


@admin.register(QuoteRequest)
class QuoteRequestAdmin(admin.ModelAdmin):
    list_display = (
        "name", "event_type", "event_date", "city_state", "whatsapp", "status",
        "created_at",
    )
    list_filter = ("status", "event_type", "event_date", "created_at")
    search_fields = ("name", "whatsapp", "email", "city_state", "message")
    readonly_fields = ("created_at",)
    date_hierarchy = "created_at"
    list_editable = ("status",)
    ordering = ("status", "-created_at")


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title", "starts_at", "event_type", "event_format", "city_state", "status",
    )
    list_filter = ("status", "event_type", "event_format", "starts_at")
    search_fields = ("title", "venue", "city_state")
    date_hierarchy = "starts_at"
    ordering = ("starts_at",)


@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ("title", "artist", "genre", "language", "featured", "active")
    list_filter = ("genre", "language", "featured", "active")
    search_fields = ("title", "artist")
    list_editable = ("featured", "active")
    ordering = ("genre", "-featured", "sort_order", "title")


@admin.register(EventFormat)
class EventFormatAdmin(admin.ModelAdmin):
    list_display = ("name", "duration_minutes", "includes_sound", "active", "sort_order")
    list_filter = ("active", "includes_sound")
    search_fields = ("name", "description")
    list_editable = ("active", "sort_order")


@admin.register(EventType)
class EventTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "active", "sort_order")
    list_filter = ("active",)
    search_fields = ("name", "description")
    list_editable = ("active", "sort_order")


@admin.register(SongGenre)
class SongGenreAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "sort_order")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("sort_order", "name")


@admin.register(MediaItem)
class MediaItemAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "active", "sort_order")
    list_filter = ("kind", "active")
    search_fields = ("title", "caption", "url")
    list_editable = ("active", "sort_order")


@admin.register(PressKit)
class PressKitAdmin(admin.ModelAdmin):
    list_display = ("title", "active", "updated_at")
    readonly_fields = ("updated_at",)


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "brand", "active", "sort_order")
    list_filter = ("category", "active")
    search_fields = ("name", "brand", "description")
    list_editable = ("active", "sort_order")
    ordering = ("category", "sort_order", "name")


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("author", "role", "approved", "created_at")
    list_filter = ("approved",)
    search_fields = ("author", "role", "quote")
    list_editable = ("approved",)
    readonly_fields = ("created_at",)


admin.site.site_header = "Dom Elvis | Gestão"
admin.site.site_title = "Dom Elvis Admin"
admin.site.index_title = "Painel de produção e eventos"
