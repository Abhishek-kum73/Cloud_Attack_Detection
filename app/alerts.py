import logging
import requests
from app.config import settings

logger = logging.getLogger(__name__)

def send_telegram_alert(ip_address: str, action_taken: str):
    """
    Sends an alert message to a configured Telegram chat.
    """
    if not settings.TELEGRAM_BOT_TOKEN or not settings.TELEGRAM_CHAT_ID:
        logger.warning("Telegram credentials not configured. Skipping alert.")
        return False
        
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    
    message = (
        f"🚨 *Cloud Intrusion Alert* 🚨\n\n"
        f"🎯 *IP Address:* `{ip_address}`\n"
        f"🛡️ *Action Taken:* {action_taken}\n\n"
        f"⚠️ Malicious activity detected (brute-force attempt)!"
    )
    
    payload = {
        "chat_id": settings.TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        logger.info(f"Alert sent successfully for IP: {ip_address}")
        return True
    except Exception as e:
        logger.error(f"Failed to send Telegram alert: {e}")
        return False
