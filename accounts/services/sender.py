# bot/services/sender.py
import requests
import os

API_BASE_URL = os.getenv("API_BASE_URL")
API_TOKEN = os.getenv("API_TOKEN")


def send_text_message(recipient: str, text: str):
    url = f"{API_BASE_URL}/send-message"

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "to": recipient,
        "text": text
    }

    try:
        res = requests.post(url, json=payload, headers=headers)
        print("📤 SENT:", res.status_code)
    except Exception as e:
        print("❌ SEND ERROR:", str(e))
