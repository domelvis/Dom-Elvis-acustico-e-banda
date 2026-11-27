from unittest.mock import patch

from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .context_processors import site_settings
from .models import Equipment, EventType, MediaItem, QuoteRequest


class SiteSocialLinksTests(SimpleTestCase):
    @override_settings(
        SOCIAL_INSTAGRAM_URL="https://www.instagram.com/domelvisguitar/",
        SOCIAL_TIKTOK_URL="https://www.tiktok.com/@domelvisguitar",
        SOCIAL_FACEBOOK_URL="https://web.facebook.com/elvis.marcelo.pereira.de.souza/",
        SOCIAL_LINKEDIN_URL="javascript:alert(1)",
    )
    def test_exposes_configured_https_profiles_only(self):
        context = site_settings(None)

        self.assertEqual(
            [(item["name"], item["url"]) for item in context["SOCIAL_LINKS"]],
            [
                ("Instagram", "https://www.instagram.com/domelvisguitar/"),
                ("TikTok", "https://www.tiktok.com/@domelvisguitar"),
                (
                    "Facebook",
                    "https://web.facebook.com/elvis.marcelo.pereira.de.souza/",
                ),
            ],
        )


class MediaItemEmbedUrlTests(SimpleTestCase):
    def test_builds_privacy_enhanced_youtube_embed(self):
        item = MediaItem(
            kind=MediaItem.Kind.YOUTUBE,
            url="https://youtu.be/AbC_123-xYz",
        )

        self.assertEqual(
            item.embed_url,
            "https://www.youtube-nocookie.com/embed/AbC_123-xYz",
        )

    def test_rejects_non_provider_hosts(self):
        item = MediaItem(
            kind=MediaItem.Kind.YOUTUBE,
            url="https://youtube.com.attacker.example/watch?v=AbC_123-xYz",
        )

        self.assertEqual(item.embed_url, "")

    def test_builds_vimeo_embed(self):
        item = MediaItem(
            kind=MediaItem.Kind.VIMEO,
            url="https://vimeo.com/123456789",
        )

        self.assertEqual(item.embed_url, "https://player.vimeo.com/video/123456789")


class QuoteRequestFlowTests(TestCase):
    def setUp(self):
        self.event_type = EventType.objects.create(
            name="Evento para teste", description="Tipo de evento usado em teste"
        )
        self.valid_payload = {
            "name": "Pessoa Contratante",
            "whatsapp": "+55 11 99999-0000",
            "email": "contratante@example.com",
            "event_type": str(self.event_type.pk),
            "event_date": "2027-05-10",
            "city_state": "São Paulo / SP",
            "audience_estimate": "120",
            "message": "Evento de lançamento",
            "consent": "on",
        }

    @patch("core.views.requests.post")
    @override_settings(WHATSAPP_NUMBER="5511999999999")
    def test_saves_lead_and_prepares_whatsapp_follow_up(self, notify_service):
        notify_service.return_value.raise_for_status.return_value = None

        response = self.client.post(reverse("quote_create"), self.valid_payload)

        self.assertRedirects(response, "/#contato", fetch_redirect_response=False)
        lead = QuoteRequest.objects.get()
        self.assertEqual(lead.email, "contratante@example.com")
        self.assertEqual(lead.audience_estimate, 120)
        self.assertEqual(lead.status, QuoteRequest.Status.NEW)
        notify_service.assert_called_once()
        follow_up_url = self.client.session["quote_whatsapp_url"]
        self.assertIn("wa.me/5511999999999", follow_up_url)

    @patch("core.views.requests.post")
    def test_rejects_lead_without_consent(self, notify_service):
        payload = {**self.valid_payload}
        payload.pop("consent")

        response = self.client.post(reverse("quote_create"), payload)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(QuoteRequest.objects.count(), 0)
        notify_service.assert_not_called()

    @patch("core.views.requests.post")
    def test_invalid_event_type_does_not_save_lead(self, notify_service):
        payload = {**self.valid_payload, "event_type": "999999"}

        response = self.client.post(reverse("quote_create"), payload)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(QuoteRequest.objects.count(), 0)
        notify_service.assert_not_called()


class EquipmentRentalPageTests(TestCase):
    def test_displays_active_equipment_and_hides_inactive_items(self):
        Equipment.objects.create(
            name="Violão de demonstração",
            category=Equipment.Category.GUITARS,
            brand="Yamaha",
            active=True,
        )
        Equipment.objects.create(
            name="Item indisponível",
            category=Equipment.Category.GUITARS,
            active=False,
        )

        response = self.client.get(reverse("equipment_rental"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Violão de demonstração")
        self.assertNotContains(response, "Item indisponível")


class MediaGalleryPageTests(TestCase):
    def test_homepage_shows_artist_history(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dom Elvis Guitar")
        self.assertContains(response, "Minha história na música começou aos 16 anos")
        self.assertContains(response, "Barulhada do Skate")
        self.assertContains(response, "Equilíbrio Mental")
        self.assertContains(response, "Miriam Rosa")

    def test_embeds_active_youtube_videos(self):
        MediaItem.objects.create(
            title="Performance ao vivo 1",
            kind=MediaItem.Kind.YOUTUBE,
            url="https://www.youtube.com/watch?v=VSzq860Hl1M",
            active=True,
        )
        MediaItem.objects.create(
            title="Performance ao vivo 2",
            kind=MediaItem.Kind.YOUTUBE,
            url="https://www.youtube.com/watch?v=9439d2rCGWw",
            active=True,
        )

        response = self.client.get(reverse("home"))

        self.assertContains(
            response,
            "https://www.youtube-nocookie.com/embed/VSzq860Hl1M",
        )
        self.assertContains(
            response,
            "https://www.youtube-nocookie.com/embed/9439d2rCGWw",
        )
