import logging
import re
from urllib.parse import quote

import requests
from django.conf import settings
from django.contrib import messages
from django.db.models import Prefetch
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST

from .forms import QuoteRequestForm
from .models import (
    Equipment, Event, EventFormat, EventType, MediaItem, PressKit, QuoteRequest, Song,
    SongGenre, Testimonial,
)

logger = logging.getLogger(__name__)


def home_context(request, quote_form=None):
    songs = Song.objects.filter(active=True).select_related("genre")
    return {
        "formats": EventFormat.objects.filter(active=True),
        "event_types": EventType.objects.filter(active=True),
        "genres": SongGenre.objects.prefetch_related(
            Prefetch("songs", queryset=songs)
        ),
        "media_items": MediaItem.objects.filter(active=True)[:6],
        "testimonials": Testimonial.objects.filter(approved=True)[:3],
        "upcoming_events": Event.objects.filter(
            starts_at__gte=timezone.now(),
            status__in=(Event.Status.CONFIRMED, Event.Status.TICKETS),
        ).select_related("event_format").order_by("starts_at")[:6],
        "press_kit": PressKit.objects.filter(active=True).first(),
        "quote_form": quote_form or QuoteRequestForm(),
        "quote_whatsapp_url": request.session.pop("quote_whatsapp_url", ""),
    }


def home(request):
    return render(request, "core/home.html", home_context(request))


def equipment_rental(request):
    return render(
        request,
        "core/equipment_rental.html",
        {"equipment_items": Equipment.objects.filter(active=True)},
    )


@require_POST
@csrf_protect
def quote_create(request):
    form = QuoteRequestForm(request.POST)
    if not form.is_valid():
        return render(
            request, "core/home.html", home_context(request, quote_form=form), status=400
        )

    lead = form.save()
    notification_payload = {
        "lead_id": lead.pk,
        "name": lead.name,
        "whatsapp": lead.whatsapp,
        "email": lead.email,
        "event_type": str(lead.event_type),
        "event_date": lead.event_date.isoformat() if lead.event_date else "",
        "city_state": lead.city_state,
        "audience_estimate": lead.audience_estimate,
        "message": lead.message,
    }
    try:
        response = requests.post(
            f"{settings.FLASK_SERVICE_URL.rstrip('/')}/internal/lead-notification",
            json=notification_payload,
            headers={"X-Internal-Token": settings.INTERNAL_SERVICE_TOKEN},
            timeout=3,
        )
        response.raise_for_status()
    except requests.RequestException:
        logger.warning(
            "Notificação do lead %s não foi entregue ao microsserviço Flask.",
            lead.pk,
            exc_info=True,
        )

    number = re.sub(r"\D", "", settings.WHATSAPP_NUMBER)
    if number:
        details = [
            "Olá, Dom Elvis! Acabei de solicitar um orçamento pelo site.",
            f"Nome: {lead.name}",
            f"WhatsApp: {lead.whatsapp}",
            f"E-mail: {lead.email or 'não informado'}",
            f"Evento: {lead.event_type}",
            f"Data: {lead.event_date.strftime('%d/%m/%Y') if lead.event_date else 'a definir'}",
            f"Cidade: {lead.city_state}",
            f"Público estimado: {lead.audience_estimate or 'não informado'}",
        ]
        if lead.message:
            details.append(f"Detalhes: {lead.message}")
        request.session["quote_whatsapp_url"] = (
            f"https://wa.me/{number}?text={quote(chr(10).join(details), safe='')}"
        )

    messages.success(
        request,
        "Solicitação recebida. Nossa equipe entrará em contato em breve.",
    )
    return redirect("/#contato")


def health(request):
    return JsonResponse({"status": "ok", "service": "django-core"})
