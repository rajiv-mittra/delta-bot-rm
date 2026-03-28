from flask import Flask, request, jsonify
from main import handle_signal
import threading
import time
import os

app = Flask(__name__)

# ----------------- DUPLICATE PROTECTION -----------------
last_signal = None
last_signal_time = 0
DUPLICATE_WINDOW = 5  # seconds


# ----------------- BACKGROUND EXECUTION -----------------
def process_signal(signal):
    print("🚀 Processing in background...")
    try:
        handle_signal(signal)
    except Exception as e:
        print("❌ ERROR while processing signal:", str(e))


# ----------------- WEBHOOK -----------------
@app.route('/webhook', methods=['POST'])
def webhook():
    global last_signal, last_signal_time

    raw_signal = request.data.decode("utf-8").strip().upper()
    current_time = time.time()

    print("\n🔥 ALERT RECEIVED 🔥")
    print(raw_signal)
    print("====================")

    # ----------------- DUPLICATE CHECK -----------------
    if raw_signal == last_signal and (current_time - last_signal_time) < DUPLICATE_WINDOW:
        print("⚠️ Duplicate signal ignored")
        return jsonify({"status": "duplicate"}), 200

    last_signal = raw_signal
    last_signal_time = current_time

    # ----------------- ASYNC EXECUTION -----------------
    if raw_signal:
        thread = threading.Thread(target=process_signal, args=(raw_signal,))
        thread.start()

    # ----------------- INSTANT RESPONSE -----------------
    return jsonify({"status": "received"}), 200


# ----------------- HEALTH CHECK -----------------
@app.route('/', methods=['GET'])
def home():
    return "Server is running 🚀", 200


# ----------------- RUN SERVER -----------------
if __name__ == "__main__":
    # for local testing
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)