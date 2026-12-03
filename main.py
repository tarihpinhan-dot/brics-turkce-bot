import requests
from bs4 import BeautifulSoup
from datetime import datetime
from zoneinfo import ZoneInfo

URL = "https://t.me/s/BRICSNews"
TIMEZONE = ZoneInfo("Europe/Istanbul")

def get_posts():
    response = requests.get(URL, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    today = datetime.now(TIMEZONE).date()
    posts = []

    for message in soup.select(".tgme_widget_message"):
        text = message.select_one(".tgme_widget_message_text")
        date = message.select_one("time")

        if not text or not date:
            continue

        timestamp = datetime.fromisoformat(
            date["datetime"]
        ).astimezone(TIMEZONE)

        if timestamp.date() != today:
            continue

        posts.append({
            "date": timestamp,
            "text": text.get_text(" ", strip=True)
        })

    return sorted(posts, key=lambda x: x["date"])

if __name__ == "__main__":
    posts = get_posts()

    print(f"Bugün bulunan gönderi: {len(posts)}")

    for post in posts:
        print("-" * 50)
        print(post["date"])
        print(post["text"])
