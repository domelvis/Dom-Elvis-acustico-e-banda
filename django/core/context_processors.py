import re

from django.conf import settings


def site_settings(request):
    return {
        "WHATSAPP_NUMBER": re.sub(r"\D", "", settings.WHATSAPP_NUMBER),
        "CONTACT_EMAIL": settings.CONTACT_EMAIL,
    }
