import os
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"

ANIME_NAME = "One Piece"

caption = """🎭🔥 GUESS THE ANIME!

🇮🇷 فارسی:
حدس بزن این انیمه چیه! 👀
جوابت رو در دیدگاه‌ها بنویس.
تقلب ممنوع! 😎

🇬🇧 English:
Can you guess the anime? 👀
Write your answer in the comments.
No cheating! 😎

⚔️ Infinity Anime ⚔️"""


# پیدا کردن عکس در Wikimedia Commons
search_url = "https://commons.wikimedia.org/w/api.php"

params = {
    "action": "query",
    "generator": "search",
    "gsrsearch": ANIME_NAME,
    "gsrnamespace": 6,
    "gsrlimit": 1,
    "prop": "imageinfo",
    "iiprop": "url",
    "format": "json"
}

response = requests.get(
    search_url,
    params=params,
    headers={
        "User-Agent": "InfinityAnimeBot/1.0"
    },
    timeout=30
)

response.raise_for_status()

data = response.json()

pages = data.get("query", {}).get("pages", {})

if not pages:
    raise Exception("No image found!")

page = next(iter(pages.values()))

image_url = page["imageinfo"][0]["url"]


# دانلود عکس
image_response = requests.get(
    image_url,
    headers={
        "User-Agent": "InfinityAnimeBot/1.0"
    },
    timeout=30
)

image_response.raise_for_status()


# ارسال عکس به تلگرام
telegram_url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"

response = requests.post(
    telegram_url,
    data={
        "chat_id": CHANNEL,
        "caption": caption
    },
    files={
        "photo": (
            "anime.jpg",
            image_response.content
        )
    },
    timeout=30
)

response.raise_for_status()

print("Photo found and sent successfully!")
