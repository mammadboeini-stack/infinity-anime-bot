import os
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"

ANIME_NAME = "Naruto"

caption = f"""🎭🔥 GUESS THE ANIME!

🇮🇷 فارسی:
حدس بزن این انیمه چیه! 👀
جوابت رو در دیدگاه‌ها بنویس.
تقلب ممنوع! 😎

🇬🇧 English:
Can you guess the anime? 👀
Write your answer in the comments.
No cheating! 😎

⚔️ Infinity Anime ⚔️"""

# جستجوی چند تصویر
search_url = "https://commons.wikimedia.org/w/api.php"

params = {
    "action": "query",
    "generator": "search",
    "gsrsearch": f"{ANIME_NAME} anime",
    "gsrnamespace": 6,
    "gsrlimit": 10,
    "prop": "imageinfo",
    "iiprop": "url",
    "format": "json"
}

response = requests.get(
    search_url,
    params=params,
    headers={"User-Agent": "InfinityAnimeBot/1.0"},
    timeout=30
)

response.raise_for_status()

data = response.json()
pages = data.get("query", {}).get("pages", {})

if not pages:
    raise Exception("No image found!")

# انتخاب بهترین نتیجه
image_url = None

for page in pages.values():

    title = page.get("title", "").lower()

    if ANIME_NAME.lower() in title:
        image_url = page["imageinfo"][0]["url"]
        break

# اگر نتیجه مناسب پیدا نشد، اولین نتیجه
if not image_url:
    page = next(iter(pages.values()))
    image_url = page["imageinfo"][0]["url"]

# دانلود عکس
image_response = requests.get(
    image_url,
    headers={"User-Agent": "InfinityAnimeBot/1.0"},
    timeout=30
)

image_response.raise_for_status()

# ارسال به تلگرام
telegram_url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"

telegram_response = requests.post(
    telegram_url,
    data={
        "chat_id": CHANNEL,
        "caption": caption
    },
    files={
        "photo": ("anime.jpg", image_response.content)
    },
    timeout=30
)

telegram
