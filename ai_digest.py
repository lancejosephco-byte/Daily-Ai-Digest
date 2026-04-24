import requests
import xml.etree.ElementTree as ET
import os
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

CATEGORIES = {
    "🧠 Frontier Models": "AI model release GPT Claude Gemini Llama 2025",
    "💼 Small Business AI": "AI tools small business productivity startup 2025",
    "🤖 Robotics AI": "robot AI humanoid Boston Dynamics Figure Tesla Optimus 2025",
    "📰 General AI Trends": "artificial intelligence news trends breakthrough 2025"
}

def fetch_news(query, max_items=4):
    url = f"https://news.google.com/rss/search?q={requests.utils.quote(query)}&hl=en-US&gl=US&ceid=US:en"
    try:
        resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        root = ET.fromstring(resp.content)
        items = []
        cutoff = datetime.now(timezone.utc) - timedelta(hours=72)
        for item in root.findall(".//item"):
            title = item.findtext("title", "").strip()
            link = item.findtext("link", "").strip()
            pub_date_str = item.findtext("pubDate", "")
            try:
                pub_date = parsedate_to_datetime(pub_date_str)
                if pub_date < cutoff:
                    continue
            except:
                pass
            if title and link:
                # Clean up title (remove source suffix like " - CNN")
                if " - " in title:
                    title = title.rsplit(" - ", 1)[0]
                items.append({"title": title[:90], "link": link})
            if len(items) >= max_items:
                break
        return items
    except Exception as e:
        print(f"Error fetching {query}: {e}")
        return []

def split_message(text, limit=4096):
    """Split long messages for Telegram's 4096 char limit."""
    if len(text) <= limit:
        return [text]
    parts = []
    while len(text) > limit:
        split_at = text.rfind("\n", 0, limit)
        if split_at == -1:
            split_at = limit
        parts.append(text[:split_at])
        text = text[split_at:].lstrip("\n")
    parts.append(text)
    return parts

def build_digest():
    manila = timezone(timedelta(hours=8))
    now = datetime.now(manila)
    date_str = now.strftime("%B %d, %Y")

    lines = []
    lines.append(f"🤖 *Your Daily AI Digest*")
    lines.append(f"📅 {date_str}  |  Past 48–72 Hours\n")

    for category, query in CATEGORIES.items():
        lines.append(f"*{category}*")
        articles = fetch_news(query)
        if articles:
            for a in articles:
                lines.append(f"• [{a['title']}]({a['link']})")
        else:
            lines.append("• No recent articles found.")
        lines.append("")

    lines.append("_Stay ahead of the curve. See you tomorrow\! 🚀_")
    return "\n".join(lines)

def send_telegram(message):
    bot_token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    
    parts = split_message(message)
    for part in parts:
        resp = requests.post(url, json={
            "chat_id": chat_id,
            "text": part,
            "parse_mode": "Markdown",
            "disable_web_page_preview": True
        })
        result = resp.json()
        if not result.get("ok"):
            print(f"Telegram error: {result}")
        else:
            print("✅ Message sent to Telegram!")

if __name__ == "__main__":
    print("Building AI digest...")
    digest = build_digest()
    print(digest)
    print("\nSending to Telegram...")
    send_telegram(digest)
