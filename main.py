import time
import feedparser
import threading
import os
from flask import Flask
from telegram import Bot

# ================= SECURE SETTINGS =================
BOT_TOKEN = os.getenv("8548080051:AAE0q1LRnb8PlKyw_TD_NIx2fBQCtHol7ok")
CHANNEL_ID = os.getenv("-1003784674326")

if not BOT_TOKEN or not CHANNEL_ID:
    raise ValueError("Missing BOT_TOKEN or CHANNEL_ID environment variables")

bot = Bot(token=BOT_TOKEN)

RSS_FEEDS = [
    "https://rsshub.app/twitter/user/tobific",
    "https://rsshub.app/twitter/user/jussy_world",
    "https://rsshub.app/twitter/user/GaurEmperor",
    "https://rsshub.app/twitter/user/CryptoTelguO",
    "https://rsshub.app/twitter/user/Gautamguptagg",
    "https://rsshub.app/twitter/user/EarnByAbhi",
    "https://rsshub.app/twitter/user/CryptoRank_VCs",
]

posted_links = set()
summary_buffer = []

# ================= SMART CLASSIFIER =================
def classify_tweet(title):
    t = title.lower()

    if "testnet" in t:
        return "🔥 Testnet Opportunities"
    if "whitelist" in t:
        return "📝 Whitelist/Open Access"
    if "retroactive" in t or "airdrop" in t:
        return "💰 Potential Rewards"
    if "points" in t or "campaign" in t:
        return "🧪 Points Campaigns"

    return "📢 Other Alpha"

# ================= AIRDROP WORKER =================
def airdrop_worker():
    print("✅ Airdrop worker started")

    while True:
        try:
            for feed_url in RSS_FEEDS:
                print(f"Checking feed: {feed_url}")
                feed = feedparser.parse(feed_url)

                for entry in feed.entries[:10]:
                    title = entry.title.strip()

                    # Skip replies
                    if title.startswith("@"):
                        continue

                    # Skip duplicates
                    if entry.link in posted_links:
                        continue

                    message = f"""🚨 New Update!

📝 {title}

🔗 {entry.link}

#crypto #airdrop
"""
                    bot.send_message(chat_id=CHANNEL_ID, text=message)

                    category = classify_tweet(title)
                    summary_buffer.append((category, title, entry.link))

                    posted_links.add(entry.link)
                    time.sleep(2)

        except Exception as e:
            print("Worker error:", e)

        time.sleep(420)

# ================= SUMMARY WORKER =================
def summary_worker():
    while True:
        time.sleep(21600)

        if not summary_buffer:
            continue

        try:
            sections = {}

            for category, title, link in summary_buffer:
                sections.setdefault(category, [])
                sections[category].append(f"• {title}\n{link}")

            summary_text = "📊 Airdrop Intelligence (Last 6 Hours)\n\n"

            for category, items in sections.items():
                summary_text += f"{category}\n"
                summary_text += "\n".join(items[:5])
                summary_text += "\n\n"

            summary_text += "#AirdropAlpha"

            bot.send_message(chat_id=CHANNEL_ID, text=summary_text)

            summary_buffer.clear()

        except Exception as e:
            print("Summary error:", e)

# ================= FLASK =================
app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is alive!"

# ================= THREADS =================
threading.Thread(target=airdrop_worker, daemon=True).start()
threading.Thread(target=summary_worker, daemon=True).start()

# ================= RUN =================
if __name__ == "__main__":
    print("🚀 Starting Flask server...")
    app.run(host="0.0.0.0", port=8080, use_reloader=False)
