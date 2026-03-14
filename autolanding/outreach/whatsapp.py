"""WhatsApp Business API client for outreach."""

from autolanding.config.settings import settings


class WhatsAppOutreach:
    """Sends demo-site links to businesses via the Meta WhatsApp Business API."""

    def __init__(self) -> None:
        self.token = settings.meta_whatsapp_token
        self.phone_number_id = settings.meta_phone_number_id

    def send_template_message(self, to_number: str, template_name: str, params: dict) -> dict:
        raise NotImplementedError("Phase 5")

    def send_text_message(self, to_number: str, body: str) -> dict:
        raise NotImplementedError("Phase 5")
