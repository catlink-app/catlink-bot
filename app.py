
import os
import json
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

TOKEN = os.environ.get("1780247443:FbChjJFARkotnBvXx_zncioQGcOoJMXim5c", "")
SECRET = os.environ.get("WEBHOOK_SECRET", "")

BASE_URL = f"https://api.telegram.org/bot1780247443:FbChjJFARkotnBvXx_zncioQGcOoJMXim5c"

CHANNEL_URL = "https://cr0.ir/Linkdonicat"
OWNER_URL = "https://cr0.ir/Cover"

WELCOME = """
🐈‍⬛ به لینکدونی Catlink خوش اومدی!

اینجا می‌تونی لینک‌های موردنظرت رو پیدا کنی،
قالب ثبت لینک دریافت کنی و با مدیریت در ارتباط باشی.

✦ یکی از گزینه‌های زیر رو انتخاب کن:
"""

BANNER = """
✦︎ ɴᴀᴍᴇ ː
✦︎ ᴍᴇᴍʙᴇʀ ː
✦︎ ʟɪɴᴋ ː

‌𝖢𝖺𝗍𝗅𝗂𝗇𝗄 ϟ @Linkdonicat
"""


def send_message(chat_id, text, keyboard=None):
    if not TOKEN:
        print("ERROR: CATLINK_API_TOKEN is missing")
        return None

    payload = {
        "chat_id": chat_id,
        "text": text
    }

    if keyboard:
        payload["reply_markup"] = {
            "inline_keyboard": keyboard
        }

    try:
        response = requests.post(
            BASE_URL + "/sendMessage",
            json=payload,
            timeout=15
        )
        print("SEND:", response.status_code, response.text)
        return response.json()

    except Exception as e:
        print("SEND ERROR:", str(e))
        return None


def main_keyboard():
    return [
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


def answer_callback(callback_id, text):
    try:
        requests.post(
            BASE_URL + "/answerCallbackQuery",
            json={
                "callback_query_id": callback_id,
                "text": text
            },
            timeout=10
        )
    except Exception as e:
        print("CALLBACK ERROR:", str(e))


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "bot": "Catlink",
        "version": "2.0"
    })


@app.route("/webhook", methods=["POST"])
def webhook():

    if SECRET:
        received = request.headers.get(
            "X-Telegram-Bot-Api-Secret-Token", ""
        )

        if received != SECRET:
            return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json(silent=True) or {}

    print(json.dumps(data, ensure_ascii=False))

    try:
        # دریافت پیام
        message = data.get("message", {})

        if message:
            chat_id = message.get("chat", {}).get("id")
            text = message.get("text", "").strip()

            if not chat_id:
                return jsonify({"ok": True})

            if text in ["/start", "/start@Linkkbot"]:
                send_message(
                    chat_id,
                    WELCOME,
                    main_keyboard()
                )

            elif text in ["/help", "راهنما"]:
                send_message(
                    chat_id,
                    "🐈‍⬛ راهنمای Catlink\n\n"
                    "از منوی اصلی یکی از سه گزینه را انتخاب کن.",
                    main_keyboard()
                )

        # دریافت کلیک دکمه
        callback = data.get("callback_query", {})

        if callback:
            callback_id = callback.get("id")
            callback_data = callback.get("data")
            chat_id = (
                callback.get("message", {})
                .get("chat", {})
                .get("id")
            )

            if callback_data == "get_banner" and chat_id:
                answer_callback(
                    callback_id,
                    "قالب ثبت لینک ارسال شد 🐈‍⬛"
                )

                send_message(chat_id, BANNER)

            else:
                answer_callback(
                    callback_id,
                    "گزینه دریافت شد!"
                )

    except Exception as e:
        print("WEBHOOK ERROR:", str(e))

    return jsonify({
        "ok": True,
        "message": "Catlink processed"
    }), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(
        host="0.0.0.0",
        port=port
    )
