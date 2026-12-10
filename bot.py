import os
import random
import requests
from datetime import datetime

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

# انیمه‌های قبلی
if os.path.exists(POSTED_FILE):
    with open(POSTED_FILE, "r", encoding="utf-8") as f:
        posted = [x.strip() for x in f if x.strip()]
else:
    posted = []

available = [x for x in ANIME_LIST if x not in posted]

if len(available) < 2:
    posted = []
    available = ANIME_LIST.copy()

# دو انیمه متفاوت برای امروز
selected = random.sample(available, 2)

ANIME_NAME = selected[0]

# موضوع روز
topics = [
    "guess",
    "character",
    "facts",
    "recommend",
    "battle"
]

day_number = datetime.utcnow().timetuple().tm_yday
topic = topics[day_number % len(topics)]

# گرفتن اطلاعات انیمه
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
    characters(sort: FAVOURITES_DESC, perPage: 1) {
      edges {
        node {
          name {
            full
          }
        }
      }
    }
  }
}
"""

def get_anime(anime_name):
    response = requests.post(
        "https://graphql.anilist.co",
        json={
            "query": query,
            "variables": {"search": anime_name}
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
        raise Exception(f"Anime not found: {anime_name}")

    return anime


def send_post(anime_name, number):
    anime = get_anime(anime_name)

    image_url = anime["coverImage"]["extraLarge"]

    anime_title = (
        anime["title"]["english"]
        or anime["title"]["romaji"]
    )

    character = "نامشخص"

    if anime.get("characters", {}).get("edges"):
        character = anime["characters"]["edges"][0]["node"]["name"]["full"]

    if topic == "guess":

        if number == 1:
            caption = f"""🎭🔥 حدس بزن انیمه چیه!

🇮🇷 فارسی:
👀 به عکس نگاه کن و اسم انیمه رو حدس بزن!
💬 جوابت رو در دیدگاه‌ها بنویس.

🇬🇧 English:
👀 Look at the picture and guess the anime!
💬 Write your answer in the comments.

⚔️ Infinity Anime ⚔️"""
        else:
            caption = f"""🎭🔥 چالش دوم امروز!

🇮🇷 فارسی:
این یکی رو هم می‌تونی حدس بزنی؟ 😎
💬 جواب رو در دیدگاه‌ها بنویس.

🇬🇧 English:
Can you guess this one too? 😎
💬 Write your answer in the comments.

⚔️ Infinity Anime ⚔️"""

    elif topic == "character":

        caption = f"""⚔️ معرفی شخصیت

🇮🇷 فارسی:
🎬 انیمه: {anime_title}
👤 شخصیت: {character}
⭐ این شخصیت رو می‌شناسی؟

🇬🇧 English:
🎬 Anime: {anime_title}
👤 Character: {character}
⭐ Do you know this character?

⚔️ Infinity Anime ⚔️"""

    elif topic == "facts":

        caption = f"""🧠🔥 اطلاعات جالب

🇮🇷 فارسی:
🎬 انیمه: {anime_title}
👀 درباره این انیمه چی می‌دونی؟
💬 نظرت رو بنویس!

🇬🇧 English:
🎬 Anime: {anime_title}
👀 What do you know about this anime?
💬 Tell us your opinion!

⚔️ Infinity Anime ⚔️"""

    elif topic == "recommend":

        caption = f"""🌟 پیشنهاد امروز

🇮🇷 فارسی:
🎬 {anime_title}
🔥 اگر دنبال یک انیمه جذاب هستی، این یکی رو امتحان کن!
⭐ از ۱۰ چه امتیازی میدی؟

🇬🇧 English:
🎬 {anime_title}
🔥 Looking for a great anime? Give this one a try!
⭐ What rating would you give it out of 10?

⚔️ Infinity Anime ⚔️"""

    else:

        caption = f"""🔥⚔️ نبرد!

🇮🇷 فارسی:
🎬 انیمه: {anime_title}
💥 به نظرت قوی‌ترین شخصیت این انیمه کیه؟
👊 اسمت رو در دیدگاه‌ها بنویس!

🇬🇧 English:
🎬 Anime: {anime_title}
💥 Who do you think is the strongest character?
👊 Write your answer in the comments!

⚔️ Infinity Anime ⚔️"""

    # دانلود عکس
    image = requests.get(
        image_url,
        headers={
            "User-Agent": "InfinityAnimeBot/1.0"
        },
        timeout=30
    )

    image.raise_for_status()

    # ارسال
    telegram_url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"

    result = requests.post(
        telegram_url,
        data={
            "chat_id": CHANNEL,
            "caption": caption
        },
        files={
            "photo": ("anime.jpg", image.content)
        },
        timeout=30
    )

    result.raise_for_status()

    print(f"✅ Post {number} sent: {anime_name}")


# ارسال دو پست
send_post(selected[0], 1)
send_post(selected[1], 2)

# ذخیره انیمه‌ها
with open(POSTED_FILE, "a", encoding="utf-8") as f:
    f.write(selected[0] + "\n")
    f.write(selected[1] + "\n")

print("🎉 Two posts completed!")
