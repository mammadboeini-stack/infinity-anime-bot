import os
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"

# اسم انیمه‌ای که می‌خواهی عکسش پیدا شود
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


# پیدا کردن عکس انیمه
search_url = "https://api.jikan.moe/v4/anime"

response = requests.get(
    search_url,
    params={
        "q": ANIME_NAME,
        "limit": 1
    },
    timeout=30
)

response.raise_for_status()

data = response.json()

if not data.get("data"):
    raise Exception("Anime not found!")

anime = data["data"][0]

image_url = anime["images"]["jpg"]["large_image_url"]


# فرستادن عکس + متن به تلگرام
telegram_url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"

response = requests.post(
    telegram_url,
    data={
        "chat_id": CHANNEL,
        "caption": caption
    },
    files={
        "photo": requests.get(image_url, timeout=30).content
    },
    timeout=30
)

response.raise_for_status()

print("Photo found and post sent successfully!")
