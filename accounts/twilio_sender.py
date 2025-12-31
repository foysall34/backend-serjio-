import os
from twilio.rest import Client

def send_whatsapp_voice(phone: str, media_url: str):
    client = Client(
        os.getenv("TWILIO_SID"),
        os.getenv("TWILIO_AUTH_TOKEN")
    )

    client.messages.create(
        from_=os.getenv("TWILIO_WHATSAPP_NUMBER"),
        to=f"whatsapp:{phone}",
        media_url=[media_url]
    )
