
import os
import logging
import requests

from flask import Flask, request, jsonify

app = Flask(__name__)

# -----------------------------
# Catroom API Configuration
# -----------------------------

TOKEN = os.getenv("CATLINK_API_TOKEN", "").strip()
SECRET = os.getenv("WEBHOOK_SECRET", "").strip()

# Official Catroom API - NOT Telegram servers
BASE_URL = f"https://cr0.ir/bot{TOKEN}"

CHANNEL_URL = "https://cr0.ir/Linkdonicat"
OWNER_URL = "https://cr0.ir/Cover"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Catlink")


# -----------------------------
# Texts
# -----------------------------

WELCOME = """🐈‍⬛ به لینکدونی Catlink خوش اومدی!

اینجا می‌تونی لینک‌های موردنظرت رو پیدا کنی،
قالب ثبت لینک دریافت کنی و با مدیریت در ارتباط باشی.

✦ یکی از گزینه‌های زیر رو انتخاب کن:"""

HELP_TEXT = """🐈‍⬛ راهنمای Catlink

🌐 ورود به لینکدونی:
برای مشاهده لینک‌ها از گزینه اول استفاده کن.

🖼 دریافت بنر ثبت لینک:
با گزینه دوم، قالب ثبت لینک رو دریافت می‌کنی.

✉️ ارتباط با مدیر:
برای ارتباط با مدیریت، گزینه سوم رو بزن."""

BANNER = """✦︎ ɴᴀᴍᴇ ː
✦︎ ᴍᴇᴍʙᴇʀ ː
✦︎ ʟɪɴᴋ ː

‌𝖢𝖺𝗍𝗅𝗂𝗇𝗄 ϟ @Linkdonicat"""


# -----------------------------
# Catroom API Request
# -----------------------------

def api_request(method, payload=None):
    if not TOKEN:
        logger.error("CATLINK_API_TOKEN is missing in Environment")
        return None

    try:
        response = requests.post(
            f"{BASE_URL}/{method}",
            json=payload or {},
            timeout=20
        )

        try:
            result = response.json()
        except ValueError:
            logger.error("API returned a non-JSON response")
            return None

        if response.status_code != 200 or not result.get("ok"):
            logger.error(
                "Catroom API error: status=%s response=%s",
                response.status_code,
                result
            )
            return None

        return result

    except requests.RequestException as error:
        logger.error("API connection error: %s", error)
        return None


# -----------------------------
# Main Menu
# -----------------------------

def main_keyboard():
    return {
        "inline_keyboard": [
            [
                {
                    "text": "🌐 ورود به لینکدونی",
                    "url": CHANNEL_URL
                }
            ],
            [
                {
                    "text": "🖼 دریافت بنر ثبت لینک",
                    "callback_data": "get_banner"
                }
            ],
            [
                {
                    "text": "✉️ ارتباط با مدیر لینکدونی",
                    "url": OWNER_URL
                }
            ]
        ]
    }


# -----------------------------
# Send Message
# -----------------------------

def send_message(chat_id, text, keyboard=None):
    payload = {
        "chat_id": chat_id,
        "text": text
    }

    if keyboard:
        payload["reply_markup"] = keyboard

    return api_request("sendMessage", payload)


# -----------------------------
# Answer Button Click
# -----------------------------

def answer_callback(callback_id, text=""):
    if not callback_id:
        return None

    return api_request(
        "answerCallbackQuery",
        {
            "callback_query_id": callback_id,
            "text": text
        }
    )


# -----------------------------
# Health Check
# -----------------------------

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "bot": "Catlink",
        "platform": "Catroom",
        "version": "3.0"
    })


# -----------------------------
# Webhook
# -----------------------------

@app.route("/webhook", methods=["POST"])
def webhook():

    # Verify webhook secret if configured
    if SECRET:
        received_secret = request.headers.get(
            "X-Telegram-Bot-Api-Secret-Token", ""
        )

        if received_secret != SECRET:
            logger.warning("Webhook secret verification failed")
            return jsonify({"ok": False}), 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"ok": True})

    try:

        # -------------------------
        # Incoming messages
        # -------------------------

        message = data.get("message")

        if isinstance(message, dict):

            chat = message.get("chat") or {}
            chat_id = chat.get("id")

            message_text = message.get("text") or ""
            message_text = message_text.strip()

            if chat_id and message_text:

                command = message_text.split()[0].lower()

                if command in ["/start", "/start@linkkbot"]:
                    send_message(
                        chat_id,
                        WELCOME,
                        main_keyboard()
                    )

                elif command in ["/help", "/help@linkkbot"] or message_text == "راهنما":
                    send_message(
                        chat_id,
                        HELP_TEXT,
                        main_keyboard()
                    )

        # -------------------------
        # Button callbacks
        # -------------------------

        callback = data.get("callback_query")

        if isinstance(callback, dict):

            callback_id = callback.get("id")
            callback_data = callback.get("data")

            callback_message = callback.get("message") or {}
            callback_chat = callback_message.get("chat") or {}
            chat_id = callback_chat.get("id")

            if callback_data == "get_banner":

                answer_callback(
                    callback_id,
                    "قالب ثبت لینک ارسال شد 🐈‍⬛"
                )

                if chat_id:
                    send_message(
                        chat_id,
                        BANNER
                    )

            else:
                answer_callback(
                    callback_id,
                    "گزینه دریافت شد!"
                )

    except Exception:
        logger.exception("Webhook processing error")

    return jsonify({"ok": True}), 200


# -----------------------------
# Run Server
# -----------------------------

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))

    app.run(
        host="0.0.0.0",
        port=port
    )
