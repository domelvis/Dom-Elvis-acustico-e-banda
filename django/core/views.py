import json
from urllib.parse import quote
import requests
from django.conf import settings
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from .models import EventFormat, EventType, SongGenre, MediaItem, Testimonial, QuoteRequest

def home(request):
    context = {
        "formats": EventFormat.objects.filter(active=True),
        "event_types": EventType.objects.filter(active=True),
        "genres": SongGenre.objects.prefetch_related("songs").order_by("sort_order"),
        "media_items": MediaItem.objects.filter(active=True).order_by("sort_order")[:3],
        "testimonials": Testimonial.objects.filter(approved=True)[:3],
    }
    return render(request, "core/home.html", context)

@require_POST
@csrf_protect
def quote_create(request):
    name = request.POST.get("name", "").strip()
    whatsapp = request.POST.get("whatsapp", "").strip()
    event_type_id = request.POST.get("event_type")
    city_state = request.POST.get("city_state", "").strip()
    event_date = request.POST.get("event_date") or None
    message = request.POST.get("message", "").strip()
    consent = request.POST.get("consent") == "on"
    if not all([name, whatsapp, event_type_id, city_state, consent]):
        messages.error(request, "Preencha os campos obrigatórios e autorize o contato.")
        return redirect("/#contato")
    try:
        event_type = EventType.objects.get(pk=event_type_id, active=True)
        lead = QuoteRequest.objects.create(
            name=name, whatsapp=whatsapp, event_type=event_type,
            event_date=event_date, city_state=city_state,
            message=message, consent=consent
        )
        # Integração best-effort: falha no serviço externo não perde o lead.
        try:
            requests.post(
                f"{settings.FLASK_SERVICE_URL}/internal/lead-notification",
                json={"lead_id": lead.pk, "name": lead.name, "event_type": str(event_type),
                      "city_state": lead.city_state},
                headers={"X-Internal-Token": settings.INTERNAL_SERVICE_TOKEN},
                timeout=3,
            )
        except requests.RequestException:
            pass
        messages.success(request, "Solicitação recebida! Vamos entrar em contato.")
    except (EventType.DoesNotExist, ValueError):
        messages.error(request, "Tipo de evento inválido. Tente novamente.")
    return redirect("/#contato")

def health(request):
    return JsonResponse({"status": "ok", "service": "django-core"})
