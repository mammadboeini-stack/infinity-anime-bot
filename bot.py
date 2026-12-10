import os
import random
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"

ANIME_LIST = [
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

POSTED_FILE = "posted_anime.txt"

# خواندن لیست انیمه‌های قبلی
if os.path.exists(POSTED_FILE):
    with open(POSTED_FILE, "r", encoding="utf-8") as f:
        posted_anime = [line.strip() for line in f if line.strip()]
else:
    posted_anime = []

# انتخاب انیمه‌ای که قبلاً ارسال نشده
available_anime = [
    anime for anime in ANIME_LIST
    if anime not in posted_anime
]

# اگر همه ارسال شده‌اند، دوباره از اول شروع کن
if not available_anime:
    posted_anime = []
    available_anime = ANIME_LIST.copy()

    with open(POSTED_FILE, "w", encoding="utf-8") as f:
        pass

ANIME_NAME = random.choice(available_anime)

print(f"🎬 Selected: {ANIME_NAME}")

# کپشن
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

# جستجوی انیمه در AniList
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

# ذخیره اسم انیمه برای جلوگیری از تکرار
with open(POSTED_FILE, "a", encoding="utf-8") as f:
    f.write(ANIME_NAME + "\n")

print(f"✅ {ANIME_NAME} posted successfully!")
