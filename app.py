import os
import logging
import requests

from flask import Flask, request, jsonify

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# تنظیمات
TOKEN = os.getenv("CATLINK_API_TOKEN", "").strip()
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "").strip()

API_BASE = f"https://cr0.ir/bot{TOKEN}/"

CHANNEL_LINK = "https://cr0.ir/Linkdonicat"
SUPPORT_LINK = "https://cr0.ir/Cover"

# متن بنر
BANNER = """✦︎ ɴᴀᴍᴇ ː ‌

✦︎ ᴍᴇᴍʙᴇʀ ː ‌

✦︎ ʟɪɴᴋ ː ‌
‌
                𝖢𝖺𝗍𝗅︎𝗂𝗇︎𝗄︎ ϟ @Linkdonicat"""

BANNER_GUIDE = "پس از کامل کردن بنر ، بنر را به پیوی پشتیانی برای ثبت بفرستید"

# قوانین ربات
RULES = """⚡ قوانین و نکات ‌⚡

1_دوستان هر لینکی که داخل چنل #لینکدونی_کت ثبت میشه همیشگیه و هیچ وقت پاک نمیشه🪎

2_بازدهی گپتون و موندگاری ممبر بستگی به برخورد و خوشامد گویی ادمینا داره🫟

3_دوستان دقت کنید هر شخصی بجز آیدی ذکر شده در چنل بهتون پیام داد کلاهبرداره🧨

4_بنر بدون عکس ثبت نمیشه تمامی بنر ها عکسدار باید باشن (دارای عکس همراه بنر)🖼

5_ثبت چنل.کانال نداریم دقت داشته باشید راجب این موضوع سوال نپرسید🏝

‼️مهم‼️
اکیدا از ارسال تعداد زیادی پیام خودداری کنید در غیر این صورت پیویتون باز نمیشه لطفا قوانین جدی بگیرید🍷"""


def api(method, data=None):
    if not TOKEN:
        raise RuntimeError("CATLINK_API_TOKEN تنظیم نشده است")

    response = requests.post(
        API_BASE + method,
        json=data or {},
        timeout=15
    )
    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(str(result))

    return result.get("result")


def send_message(chat_id, text, keyboard=None):
    data = {
        "chat_id": chat_id,
        "text": text
    }

    if keyboard:
        data["reply_markup"] = {
            "inline_keyboard": keyboard
        }

    return api("sendMessage", data)


def answer_callback(callback_id, text=""):
    try:
        api("answerCallbackQuery", {
            "callback_query_id": callback_id,
            "text": text
        })
    except Exception:
        logging.exception("Callback answer failed")


def show_menu(chat_id):
    keyboard = [
        [
            {
                "text": "🦥 لینکدونی",
                "url": CHANNEL_LINK
            }
        ],
        [
            {
                "text": "📤 دریافت بنر",
                "callback_data": "get_banner"
            }
        ],
        [
            {
                "text": "🧑‍💼 ارسال بنر به پشتیبانی",
                "url": SUPPORT_LINK
            }
        ],
        [
            {
                "text": "📜 قوانین",
                "callback_data": "show_rules"
            }
        ]
    ]

    send_message(
        chat_id,
        "به ربات لینکدونی خوش آمدی! 🐱\n\nیکی از گزینه‌های زیر را انتخاب کن:",
        keyboard
    )


def handle_message(message):
    chat_id = message.get("chat", {}).get("id")

    if not chat_id:
        return

    text = (message.get("text") or "").strip()

    if text.startswith("/start") or text == "/menu":
        show_menu(chat_id)
    else:
        show_menu(chat_id)


def handle_callback(callback):
    callback_id = callback.get("id")
    data = callback.get("data", "")

    message = callback.get("message") or {}
    chat_id = message.get("chat", {}).get("id")

    if not callback_id or not chat_id:
        return

    if data == "get_banner":
        answer_callback(callback_id)
        send_message(chat_id, BANNER)
        send_message(chat_id, BANNER_GUIDE)

    elif data == "show_rules":
        answer_callback(callback_id)
        send_message(chat_id, RULES)

    else:
        answer_callback(callback_id)
        show_menu(chat_id)


@app.route("/", methods=["GET"])
def home():
    return "Linkdoni bot is running!", 200


@app.route("/webhook", methods=["POST"])
def webhook():

    if WEBHOOK_SECRET:
        received_secret = request.headers.get(
            "X-Telegram-Bot-Api-Secret-Token", ""
        )

        if received_secret != WEBHOOK_SECRET:
            return jsonify({
                "ok": False,
                "error": "Unauthorized"
            }), 403

    update = request.get_json(silent=True) or {}

    try:
        if "message" in update:
            handle_message(update["message"])

        elif "callback_query" in update:
            handle_callback(update["callback_query"])

    except Exception:
        logging.exception("Update processing failed")

    return jsonify({"ok": True}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "10000"))
    app.run(host="0.0.0.0", port=port)
