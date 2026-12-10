import os
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"

ANIME_FILE = "today_anime.txt"


# -------------------------
# گرفتن یک انیمه جدید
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
    description(asHtml: false)
  }
}
"""


def get_anime():

    response = requests.post(
        "https://graphql.anilist.co",
        json={"query": query},
        headers={
            "User-Agent": "InfinityAnimeBot/1.0"
        },
        timeout=30
    )

    response.raise_for_status()

    data = response.json()
    anime = data["data"]["Media"]

    return anime


# -------------------------
# صبح: سؤال
# -------------------------

def morning_post():

    anime = get_anime()

    anime_id = str(anime["id"])
    anime_name = anime["title"]["english"] or anime["title"]["romaji"]
    image_url = anime["coverImage"]["extraLarge"]

    # ذخیره اطلاعات برای پست شب
    with open(ANIME_FILE, "w", encoding="utf-8") as f:
        f.write(anime_id + "\n")
        f.write(anime_name + "\n")
        f.write(image_url + "\n")

    caption = f"""🎭🔥 چالش امروز!

🇮🇷 فارسی:
👀 به عکس نگاه کن و حدس بزن این چه انیمه‌ایه!

💬 جوابت رو در دیدگاه‌ها بنویس.
❌ جواب رو لو نده!

🇬🇧 English:
👀 Look at the picture and guess the anime!

💬 Write your answer in the comments.
❌ Don't spoil the answer!

🌟 Infinity Anime 🌟"""

    send_photo(image_url, caption)

    print("✅ سوال امروز ارسال شد!")
    print(f"🎬 جواب ذخیره شد: {anime_name}")


# -------------------------
# شب: جواب
# -------------------------

def evening_post():

    if not os.path.exists(ANIME_FILE):
        raise Exception("اطلاعات پست صبح پیدا نشد!")

    with open(ANIME_FILE, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    anime_name = lines[1]
    image_url = lines[2]

    caption = f"""✅🔥 جواب چالش امروز!

🇮🇷 فارسی:

🎬 جواب:
{anime_name}

👏 اگر درست حدس زدی، کارت عالی بود!

💬 امتیازت رو از ۱۰ بنویس.

🇬🇧 English:

🎬 Answer:
{anime_name}

👏 If you guessed it correctly, great job!

💬 Rate this anime from 1 to 10.

🌟 Infinity Anime 🌟"""

    send_photo(image_url, caption)

    print("✅ جواب امروز ارسال شد!")


# -------------------------
# ارسال عکس به تلگرام
# -------------------------

def send_photo(image_url, caption):

    image_response = requests.get(
        image_url,
        headers={
            "User-Agent": "InfinityAnimeBot/1.0"
        },
        timeout=30
    )

    image_response.raise_for_status()

    telegram_url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"

    response = requests.post(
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

    response.raise_for_status()


# -------------------------
# مشخص کردن نوبت
# -------------------------

POST_NUMBER = os.environ.get("POST_NUMBER", "1")

if POST_NUMBER == "1":
    morning_post()
else:
    evening_post()
