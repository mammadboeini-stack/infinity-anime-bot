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
TYPE_FILE = "post_type.txt"


# -------------------------
# انتخاب انیمه بدون تکرار
# -------------------------

if os.path.exists(POSTED_FILE):
    with open(POSTED_FILE, "r", encoding="utf-8") as f:
        posted = [x.strip() for x in f if x.strip()]
else:
    posted = []

available = [x for x in ANIME_LIST if x not in posted]

if not available:
    posted = []
    available = ANIME_LIST.copy()

ANIME_NAME = random.choice(available)


# -------------------------
# انتخاب نوع پست
# -------------------------

post_types = [
    "guess",
    "introduce",
    "character",
    "facts",
    "battle",
    "recommend"
]

if os.path.exists(TYPE_FILE):
    with open(TYPE_FILE, "r", encoding="utf-8") as f:
        old_type = f.read().strip()
else:
    old_type = ""

available_types = [x for x in post_types if x != old_type]

POST_TYPE = random.choice(available_types)

with open(TYPE_FILE, "w", encoding="utf-8") as f:
    f.write(POST_TYPE)


# -------------------------
# گرفتن اطلاعات انیمه
# -------------------------

query = """
query ($search: String) {
  Media(search: $search, type: ANIME) {
    title {
      romaji
      english
    }
    description(asHtml: false)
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

english_name = anime["title"]["english"] or anime["title"]["romaji"]

character = "Unknown"

if anime.get("characters", {}).get("edges"):
    character = anime["characters"]["edges"][0]["node"]["name"]["full"]


# -------------------------
# ساخت متن پست
# -------------------------

if POST_TYPE == "guess":

    caption = f"""🎭🔥 GUESS THE ANIME!

👀 حدس بزن این انیمه چیه؟

🇮🇷 اسم انیمه رو در دیدگاه‌ها بنویس!

🇬🇧 Can you guess this anime?
Write your answer in the comments!

⚔️ Infinity Anime ⚔️"""


elif POST_TYPE == "introduce":

    caption = f"""⭐ معرفی انیمه

🎬 {english_name}

🔥 یکی از انیمه‌های جذاب برای تماشا!

👀 اگر این انیمه رو دیدی، نظرت رو بگو.

⚔️ Infinity Anime ⚔️"""


elif POST_TYPE == "character":

    caption = f"""⚔️ شخصیت انیمه

🎬 انیمه: {english_name}

👤 شخصیت: {character}

🔥 این شخصیت رو می‌شناسی؟

نظرت درباره این شخصیت چیه؟ 👀

⚔️ Infinity Anime ⚔️"""


elif POST_TYPE == "facts":

    caption = f"""🧠🔥 اطلاعات جالب

🎬 انیمه: {english_name}

⭐ امروز نوبت این انیمه است!

👀 چندتا اطلاعات جالب درباره این انیمه می‌دونستی؟

نظرت رو بنویس 👇

⚔️ Infinity Anime ⚔️"""


elif POST_TYPE == "battle":

    caption = f"""🔥⚔️ BATTLE TIME!

🎬 انیمه: {english_name}

👀 به نظرت قوی‌ترین شخصیت این انیمه کیه؟

💥 اسم شخصیت موردنظرت رو بنویس!

⚔️ Infinity Anime ⚔️"""


else:

    caption = f"""🌟 پیشنهاد امروز

🎬 {english_name}

🔥 اگر دنبال یک انیمه جذاب هستی، این یکی رو هم امتحان کن!

⭐ بهش از ۱۰ چند میدی؟

⚔️ Infinity Anime ⚔️"""


# -------------------------
# دانلود عکس
# -------------------------

image_response = requests.get(
    image_url,
    headers={
        "User-Agent": "InfinityAnimeBot/1.0"
    },
    timeout=30
)

image_response.raise_for_status()


# -------------------------
# ارسال به تلگرام
# -------------------------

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


# -------------------------
# ذخیره انیمه ارسال‌شده
# -------------------------

with open(POSTED_FILE, "a", encoding="utf-8") as f:
    f.write(ANIME_NAME + "\n")

print(f"✅ Post sent!")
print(f"🎬 Anime: {ANIME_NAME}")
print(f"📝 Type: {POST_TYPE}")
