import re
from urllib.parse import urlparse

from django.conf import settings


def site_settings(request):
    social_profiles = (
        ("Instagram", "instagram", settings.SOCIAL_INSTAGRAM_URL),
        ("TikTok", "tiktok", settings.SOCIAL_TIKTOK_URL),
        ("Facebook", "facebook", settings.SOCIAL_FACEBOOK_URL),
        ("LinkedIn", "linkedin", settings.SOCIAL_LINKEDIN_URL),
    )
    social_links = [
        {"name": name, "icon": icon, "url": url}
        for name, icon, url in social_profiles
        if urlparse(url).scheme == "https" and urlparse(url).netloc
    ]
    return {
        "WHATSAPP_NUMBER": re.sub(r"\D", "", settings.WHATSAPP_NUMBER),
        "CONTACT_EMAIL": settings.CONTACT_EMAIL,
        "SOCIAL_LINKS": social_links,
    }
