from django import forms
from django.core.exceptions import ValidationError

from .models import EventType, QuoteRequest


class QuoteRequestForm(forms.ModelForm):
    message = forms.CharField(
        label="Detalhes",
        required=False,
        max_length=2000,
        widget=forms.Textarea(
            attrs={
                "rows": 3,
                "placeholder": "Local, horário, público e formato desejado",
            }
        ),
    )

    class Meta:
        model = QuoteRequest
        fields = (
            "name", "whatsapp", "email", "event_type", "event_date", "city_state",
            "audience_estimate", "message", "consent",
        )
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name", "placeholder": "Seu nome"}),
            "whatsapp": forms.TelInput(
                attrs={"autocomplete": "tel", "placeholder": "(11) 99999-9999"}
            ),
            "email": forms.EmailInput(
                attrs={"autocomplete": "email", "placeholder": "voce@exemplo.com"}
            ),
            "event_type": forms.Select(attrs={"aria-label": "Tipo de evento"}),
            "event_date": forms.DateInput(attrs={"type": "date"}),
            "city_state": forms.TextInput(attrs={"placeholder": "Ex.: São Paulo / SP"}),
            "audience_estimate": forms.NumberInput(
                attrs={"min": "1", "placeholder": "Ex.: 150"}
            ),
            "consent": forms.CheckboxInput(),
        }
        labels = {
            "name": "Nome *",
            "whatsapp": "WhatsApp / telefone *",
            "email": "E-mail",
            "event_type": "Tipo de evento *",
            "event_date": "Data pretendida",
            "city_state": "Cidade / Estado *",
            "audience_estimate": "Público estimado",
            "message": "Detalhes",
            "consent": (
                "Autorizo o contato para tratar desta solicitação e o uso dos dados "
                "para essa finalidade."
            ),
        }
        error_messages = {
            "consent": {"required": "Autorize o contato para enviar a solicitação."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["event_type"].queryset = EventType.objects.filter(active=True)
        self.fields["event_type"].empty_label = "Selecione o tipo de evento"
        self.fields["event_date"].required = False
        self.fields["audience_estimate"].required = False
        self.fields["message"].required = False
        self.fields["consent"].widget.attrs["required"] = "required"

    def clean_consent(self):
        consent = self.cleaned_data["consent"]
        if not consent:
            raise ValidationError(
                "Autorize o contato para enviar a solicitação.", code="required"
            )
        return consent

    def clean_audience_estimate(self):
        estimate = self.cleaned_data["audience_estimate"]
        if estimate is not None and estimate < 1:
            raise ValidationError("Informe um público estimado maior que zero.")
        return estimate
