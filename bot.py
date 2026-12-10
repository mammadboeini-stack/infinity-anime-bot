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
    "Solo Leveling"
]

random.shuffle(anime_list)

image_url = None
anime_name = None

# پیدا کردن یک انیمه که عکس داشته باشد
for name in anime_list:

    try:
        response = requests.get(
            "https://commons.wikimedia.org/w/api.php",
            params={
                "action": "query",
                "generator": "search",
                "gsrsearch": name,
                "gsrnamespace": 6,
                "gsrlimit": 1,
                "prop": "imageinfo",
                "iiprop": "url",
                "format": "json"
            },
            headers={
                "User-Agent": "InfinityAnimeBot/1.0"
            },
            timeout=30
        )

        response.raise_for_status()

        data = response.json()
        pages = data.get("query", {}).get("pages", {})

        if pages:
            page = next(iter(pages.values()))
            image_url = page["imageinfo"][0]["url"]
            anime_name = name
            break

    except Exception as e:
        print(f"Could not find {name}: {e}")

if not image_url:
    raise Exception("No anime image was found!")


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

print(f"✅ Posted successfully: {anime_name}")
