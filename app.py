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
CHANNEL_ID = "@Linkdonicat"
CHANNEL_LINK = "https://cr0.ir/Linkdonicat"
SUPPORT_LINK = "https://cr0.ir/Cover"

# متن بنر
BANNER = """✦︎ ɴᴀᴍᴇ ː ‌

✦︎ ᴍᴇᴍʙᴇʀ ː ‌

✦︎ ʟɪɴᴋ ː ‌
‌
                𝖢𝖺𝗍𝗅︎𝗂𝗇︎𝗄︎ ϟ @Linkdonicat"""

BANNER_GUIDE = "پس از کامل کردن بنر ، بنر را به پیوی پشتیانی برای ثبت بفرستید"


def api(method, data=None):
    if not TOKEN:
        raise RuntimeError("CATLINK_API_TOKEN تنظیم نشده است")

    response = requests.post(
        API_BASE + method,
        json=data or {},
        timeout=20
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
        data["reply_markup"] = {"inline_keyboard": keyboard}

    return api("sendMessage", data)


def answer_callback(callback_id, text=""):
    try:
        api("answerCallbackQuery", {
            "callback_query_id": callback_id,
            "text": text
        })
    except Exception:
        logging.exception("Callback answer failed")


def is_member(user_id):
    try:
        member = api("getChatMember", {
            "chat_id": CHANNEL_ID,
            "user_id": user_id
        })

        status = member.get("status", "")
        if status in ("creator", "administrator", "member"):
            return True

        if status == "restricted" and member.get("is_member"):
            return True

        return False

    except Exception:
        logging.exception("Membership check failed")
        return False


def show_join(chat_id):
    keyboard = [
        [
            {
                "text": "ورود به کانال",
                "url": CHANNEL_LINK
            }
        ],
        [
            {
                "text": "تأیید عضویت",
                "callback_data": "check_join"
            }
        ]
    ]

    send_message(
        chat_id,
        "برای استفاده از ربات، ابتدا عضو کانال لینکدونی شو. 🌱\n\nبعد از عضویت، دکمه «تأیید عضویت» را بزن.",
        keyboard
    )


def show_menu(chat_id):
    keyboard = [
        [
            {
                "text": "لینکدونی",
                "url": CHANNEL_LINK
            }
        ],
        [
            {
                "text": "دریافت بنر",
                "callback_data": "get_banner"
            }
        ],
        [
            {
                "text": "ارسال بنر به پشتیبانی",
                "url": SUPPORT_LINK
            }
        ]
    ]

    send_message(
        chat_id,
        "به ربات لینکدونی خوش آمدی! 🐱\n\nیکی از گزینه‌های زیر را انتخاب کن:",
        keyboard
    )


def handle_message(message):
    chat = message.get("chat", {})
    chat_id = chat.get("id")
    user_id = message.get("from", {}).get("id")
    text = (message.get("text") or "").strip()

    if not chat_id or not user_id:
        return

    # شروع ربات
    if text.startswith("/start"):
        if is_member(user_id):
            show_menu(chat_id)
        else:
            show_join(chat_id)
        return

    # هیچ قابلیتی قبل از عضویت فعال نیست
    if not is_member(user_id):
        show_join(chat_id)
        return

    if text == "/menu":
        show_menu(chat_id)
    else:
        show_menu(chat_id)


def handle_callback(callback):
    callback_id = callback.get("id")
    data = callback.get("data", "")
    user_id = callback.get("from", {}).get("id")
    message = callback.get("message") or {}
    chat_id = message.get("chat", {}).get("id")

    if not callback_id or not user_id or not chat_id:
        return

    if data == "check_join":
        if is_member(user_id):
            answer_callback(callback_id, "عضویت تأیید شد ✅")
            show_menu(chat_id)
        else:
            answer_callback(callback_id, "هنوز عضو کانال نیستی!")
            show_join(chat_id)
        return

    # کنترل عضویت برای تمام دکمه‌های داخلی
    if not is_member(user_id):
        answer_callback(callback_id, "ابتدا عضو کانال شو.")
        show_join(chat_id)
        return

    if data == "get_banner":
        answer_callback(callback_id)
        send_message(chat_id, BANNER)
        send_message(chat_id, BANNER_GUIDE)

    else:
        answer_callback(callback_id)
        show_menu(chat_id)


@app.route("/", methods=["GET"])
def home():
    return "Linkdoni bot is running!", 200


@app.route("/webhook", methods=["POST"])
def webhook():
    # بررسی رمز وب‌هوک، در صورت تنظیم بودن
    if WEBHOOK_SECRET:
        received_secret = request.headers.get(
            "X-Telegram-Bot-Api-Secret-Token", ""
        )
        if received_secret != WEBHOOK_SECRET:
            return jsonify({"ok": False, "error": "Unauthorized"}), 403

    update = request.get_json(silent=True) or {}

    try:
        if "message" in update:
            handle_message(update["message"])

        elif "callback_query" in update:
            handle_callback(update["callback_query"])

    except Exception:
        logging.exception("Update processing failed")

    # پاسخ موفق به وب‌هوک برای جلوگیری از تحویل تکراری
    return jsonify({"ok": True}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "10000"))
    app.run(host="0.0.0.0", port=port)
