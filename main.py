import requests
import re
import argostranslate.package
import argostranslate.translate
from bs4 import BeautifulSoup
from datetime import datetime
from zoneinfo import ZoneInfo

URL = "https://t.me/s/BRICSNews"
TIMEZONE = ZoneInfo("Europe/Istanbul")

def get_posts():
    response = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    today = datetime.now(TIMEZONE).date()
    posts = []

    messages = soup.select(".tgme_widget_message")
    print(f"Sayfada bulunan toplam mesaj: {len(messages)}")

    for message in messages:
        text = message.select_one(".tgme_widget_message_text")
        time_element = message.select_one("time[datetime]")

        if not text or not time_element:
            continue

        try:
            timestamp = datetime.fromisoformat(
                time_element["datetime"].replace("Z", "+00:00")
            ).astimezone(TIMEZONE)
        except (ValueError, TypeError):
            continue

        if timestamp.date() != today:
            continue

        posts.append({
            "date": timestamp,
            "text": text.get_text(" ", strip=True),
        })

    return sorted(posts, key=lambda x: x["date"])

def setup_translation():
    argostranslate.package.update_package_index()
    packages = argostranslate.package.get_available_packages()
    package = next(p for p in packages if p.from_code == "en" and p.to_code == "tr")
    argostranslate.package.install_from_path(package.download())

def translate_news(text):
    text = re.sub(r"@BRICSNews\b", "", text, flags=re.I).strip()
    text = re.sub(r"^(JUST IN|BREAKING)\s*:\s*", "", text, flags=re.I)
    return argostranslate.translate.translate(text, "en", "tr")

if __name__ == "__main__":
    posts = get_posts()
    print(f"Bugün bulunan gönderi: {len(posts)}")

    if posts:
        setup_translation()

    for post in posts:
        print("-" * 50)
        print(post["date"])
        print("Orijinal:", post["text"])
        print("Turkce taslak:", translate_news(post["text"]))
