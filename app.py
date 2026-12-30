
import os
import json
from flask import Flask, request, jsonify

app = Flask(__name__)

SECRET = os.environ.get("WEBHOOK_SECRET", "")

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "bot": "Catlink",
        "message": "Catlink server is running!"
    })

@app.route("/webhook", methods=["POST"])
def webhook():
    if SECRET:
        received = request.headers.get(
            "X-Telegram-Bot-Api-Secret-Token", ""
        )
        if received != SECRET:
            return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json(silent=True)

    print(json.dumps(data, ensure_ascii=False, indent=2))

    return jsonify({
        "ok": True,
        "message": "Update received"
    }), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
