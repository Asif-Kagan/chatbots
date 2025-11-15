from twilio.rest import Client
from twilio.base.exceptions import TwilioException

from app.core.config import settings


class TwilioService:
    def __init__(self):
        self.client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        self.whatsapp_number = settings.TWILIO_WHATSAPP_NUMBER

    async def send_whatsapp_message(self, to: str, message: str) -> bool:
        try:
            self.client.messages.create(
                body=message,
                from_=self.whatsapp_number,
                to=f"whatsapp:{to}",
            )
            return True
        except TwilioException:
            return False

    def validate_webhook(self, signature: str, url: str, params: dict) -> bool:
        from twilio.request_validator import RequestValidator
        validator = RequestValidator(settings.TWILIO_AUTH_TOKEN)
        return validator.validate(url, params, signature)

