import os
import random
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"

anime_list = [
    "One Piece",
    "Naruto",
    "Bleach",
    "Demon Slayer",
    "Attack on Titan",
    "Jujutsu Kaisen",
    "Death Note",
    "Dragon Ball",
    "Solo Leveling",
    "My Hero Academia"
]

ANIME_NAME = random.choice(anime_list)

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


# پیدا کردن عکس انیمه از AniList
query = """
query ($search: String) {
  Media(search: $search, type: ANIME) {
    title {
      romaji
      english
    }
    coverImage {
      extraLarge
    }
  }
}
"""

response = requests.post(
    "https://graphql.anilist.co",
    json={
        "query": query,
        "variables": {
            "search": ANIME_NAME
        }
    },
    headers={
        "User-Agent": "InfinityAnimeBot/1.0"
    },
    timeout=30
)

response.raise_for_status()

data = response.json()

anime = data.get("data", {}).get("Media")

if not anime:
    raise Exception("Anime not found!")

image_url = anime["coverImage"]["extraLarge"]


# دانلود عکس
image_response = requests.get(
    image_url,
    headers={
        "User-Agent": "InfinityAnimeBot/1.0"
    },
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

telegram_response.raise_for_status()

print(f"✅ Posted: {ANIME_NAME}")
