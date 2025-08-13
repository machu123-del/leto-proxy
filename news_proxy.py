from flask import Flask, jsonify
import requests
import firebase_admin
from firebase_admin import credentials, db
import random
import time
import os
import threading

# ==== CONFIG ====
GNEWS_API_KEY = "edf91288b47ef1a21b4c3156723b32cc"  # your GNews key
FIREBASE_DB_URL = "https://lenux-app-default-rtdb.asia-southeast1.firebasedatabase.app"
FILENAME = "serviceAccountKey.json"
POST_INTERVAL = 3600  # seconds (1 hour) — change to 10 for testing
# ================

# 🔍 Search for Firebase key anywhere on C:\
import os
FIREBASE_CRED_PATH = os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")
print(f"✅ Using service account key from: {FIREBASE_CRED_PATH}")



# Initialize Flask
app = Flask(__name__)

# Initialize Firebase
cred = credentials.Certificate(FIREBASE_CRED_PATH)
firebase_admin.initialize_app(cred, {
    "databaseURL": FIREBASE_DB_URL
})
print("✅ Firebase initialized successfully")

def get_random_author():
    names = ["Alex Parker", "Sam Rivera", "Jordan Lee", "Taylor Scott", "Morgan Gray"]
    return random.choice(names)

def post_news():
    try:
        url = f"https://gnews.io/api/v4/top-headlines?category=general&lang=en&country=us&apikey=edf91288b47ef1a21b4c3156723b32cc"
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
    app.run(port=5000, debug=True)
