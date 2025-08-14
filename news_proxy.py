from flask import Flask, jsonify
import requests
import firebase_admin
from firebase_admin import credentials, db
import random
import time
import os
import threading
import json

# ==== CONFIG ====
GNEWS_API_KEY = os.environ.get("GNEWS_API_KEY")  # From Render env vars
FIREBASE_DB_URL = "https://lenux-app-default-rtdb.asia-southeast1.firebasedatabase.app"
POST_INTERVAL = 3600  # 1 hour
# ================

# 🔹 Load Firebase credentials from environment variable
service_account_json = os.environ.get("SERVICE_ACCOUNT_JSON")
if not service_account_json:
    raise ValueError("❌ Missing SERVICE_ACCOUNT_JSON environment variable")

service_account_dict = json.loads(service_account_json)

# Initialize Flask
app = Flask(__name__)

# Initialize Firebase
cred = credentials.Certificate(service_account_dict)
firebase_admin.initialize_app(cred, {
    "databaseURL": FIREBASE_DB_URL
})
print("✅ Firebase initialized successfully")

def get_random_author():
    names = ["Alex Parker", "Sam Rivera", "Jordan Lee", "Taylor Scott", "Morgan Gray"]
    return random.choice(names)

def post_news():
    try:
        if not GNEWS_API_KEY:
            print("❌ Missing GNEWS_API_KEY environment variable")
            return

        url = f"https://gnews.io/api/v4/top-headlines?category=general&lang=en&country=us&apikey={GNEWS_API_KEY}"
        res = requests.get(url)
        data = res.json()

        if "articles" not in data or not data["articles"]:
            print("❌ No articles found")
            return

        article = random.choice(data["articles"])
        post = {
            "image": article.get("image", ""),
            "heading": article.get("title", "Breaking News"),
            "tag": "news",
            "message": article.get("description", "No description available."),
            "username": get_random_author(),
            "timestamp": int(time.time() * 1000)
        }

        # Push to Firebase
        db.reference("posts").child(str(post["timestamp"])).set(post)
        print(f"✅ Posted news: {post['heading']}")
    except Exception as e:
        print(f"❌ Error: {e}")

def auto_post_loop():
    while True:
        post_news()
        time.sleep(POST_INTERVAL)

@app.route("/fetch-news")
def fetch_news():
    post_news()
    return jsonify({"status": "manual trigger sent"})

if __name__ == "__main__":
    # Start auto-post loop in background
    threading.Thread(target=auto_post_loop, daemon=True).start()
    app.run(host="0.0.0.0", port=5000)
