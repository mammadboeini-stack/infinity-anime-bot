import os
import requests
from datetime import datetime

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"

POSTED_FILE = "posted_anime.txt"

# موضوع‌های روز
TOPICS = [
    "guess",
    "character",
    "facts",
    "recommend",
    "battle"
]

# -------------------------
# خواندن انیمه‌های قبلی
# -------------------------

if os.path.exists(POSTED_FILE):
    with open(POSTED_FILE, "r", encoding="utf-8") as f:
        posted = set(x.strip() for x in f if x.strip())
else:
    posted = set()


# -------------------------
# انتخاب تصادفی از AniList
# -------------------------

query = """
query {
  Media(
    type: ANIME
    isAdult: false
    sort: RANDOM
    perPage: 1
  ) {
    id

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


def get_random_anime():

    for attempt in range(20):

        response = requests.post(
            "https://graphql.anilist.co",
            json={
                "query": query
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
            continue

        anime_id = str(anime["id"])

        # اگر قبلاً ارسال نشده
        if anime_id not in posted:
            return anime, anime_id

    raise Exception("Could not find a new anime.")


anime, anime_id = get_random_anime()


# -------------------------
# اطلاعات انیمه
# -------------------------

anime_name = (
    anime["title"]["english"]
    or anime["title"]["romaji"]
)

image_url = anime["coverImage"]["extraLarge"]

character = "Unknown"

if anime.get("characters", {}).get("edges"):
    character = anime["characters"]["edges"][0]["node"]["name"]["full"]


# -------------------------
# موضوع همان روز
# -------------------------

today = datetime.utcnow().date()

day_number = today.toordinal()

topic = TOPICS[day_number % len(TOPICS)]


# -------------------------
# تشخیص نوبت پست
# -------------------------

post_number = os.environ.get("POST_NUMBER", "1")


# -------------------------
# ساخت متن فارسی + انگلیسی
# -------------------------

if topic == "guess":

    if post_number == "1":

        caption = f"""🎭🔥 حدس بزن انیمه چیه!

🇮🇷 فارسی:
👀 به عکس نگاه کن و اسم انیمه رو حدس بزن!
💬 جوابت رو در دیدگاه‌ها بنویس.
تقلب ممنوع! 😎

🇬🇧 English:
👀 Look at the picture and guess the anime!
💬 Write your answer in the comments.
No cheating! 😎

⚔️ Infinity Anime ⚔️"""

    else:

        caption = f"""🎭🔥 چالش دوم امروز!

🇮🇷 فارسی:
👀 این یکی رو هم می‌تونی حدس بزنی؟
💬 جواب رو در دیدگاه‌ها بنویس!

🇬🇧 English:
👀 Can you guess this one too?
💬 Write your answer in the comments!

⚔️ Infinity Anime ⚔️"""


elif topic == "character":

    caption = f"""⚔️🔥 شخصیت امروز

🇮🇷 فارسی:
🎬 انیمه: {anime_name}
👤 شخصیت: {character}

⭐ این شخصیت رو می‌شناسی؟
💬 نظرت درباره این شخصیت چیه؟

🇬🇧 English:
🎬 Anime: {anime_name}
👤 Character: {character}

⭐ Do you know this character?
💬 What do you think about them?

⚔️ Infinity Anime ⚔️"""


elif topic == "facts":

    caption = f"""🧠🔥 اطلاعات جالب

🇮🇷 فارسی:
🎬 انیمه: {anime_name}

👀 درباره این انیمه چی می‌دونی؟
💬 نظرت رو در دیدگاه‌ها بنویس!

🇬🇧 English:
🎬 Anime: {anime_name}

👀 What do you know about this anime?
💬 Tell us your opinion!

⚔️ Infinity Anime ⚔️"""


elif topic == "recommend":

    caption = f"""🌟🔥 پیشنهاد امروز

🇮🇷 فارسی:
🎬 {anime_name}

اگر دنبال یک انیمه جذاب هستی،
این یکی رو هم امتحان کن! 😎

⭐ از ۱۰ چه امتیازی بهش میدی؟

🇬🇧 English:
🎬 {anime_name}

Looking for a great anime?
Give this one a try! 😎

⭐ What rating would you give it out of 10?

⚔️ Infinity Anime ⚔️"""


else:

    caption = f"""🔥⚔️ نبرد امروز!

🇮🇷 فارسی:
🎬 انیمه: {anime_name}

💥 به نظرت قوی‌ترین شخصیت این انیمه کیه؟
👊 جواب خودت رو بنویس!

🇬🇧 English:
🎬 Anime: {anime_name}

💥 Who do you think is the strongest character?
👊 Write your answer!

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
    f.write(anime_id + "\n")

print("✅ Post sent successfully!")
print(f"🎬 Anime: {anime_name}")
print(f"📅 Topic: {topic}")
print(f"📝 Post number: {post_number}")
