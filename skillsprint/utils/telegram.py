import frappe
import requests


def get_settings():

    settings = frappe.get_single("Telegram")

    if not settings.enable:
        return None

    return {
        "username": settings.bot_username,
        "token": settings.get_password("bot_token")
    }

def send_message(chat_id, message):

    settings = get_telegram_settings()

    if not settings:
        return

    url = (
        f"https://api.telegram.org/bot"
        f"{settings['token']}/sendMessage"
    )

    requests.post(
        url,
        json={
            "chat_id": chat_id,
            "text": message,
        },
    )

def send_telegram_message(chat_id, text):

    telegram = frappe.get_single("Telegram Settings")

    if not telegram.enabled:
        return

    bot = Bot(token=telegram.bot_token)

    bot.send_message(
        chat_id=chat_id,
        text=text
    )