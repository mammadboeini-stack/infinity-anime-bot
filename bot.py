import os
import random
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"
POST_NUMBER = os.environ.get("POST_NUMBER", "morning")

ANILIST_URL = "https://graphql.anilist.co"


# =========================
# پیدا کردن انیمه
# =========================
def get_random_anime():
    page = random.randint(1, 100)

    query = """
    query ($page: Int) {
        Page(page: $page, perPage: 1) {
            media(
                type: ANIME
                isAdult: false
                sort: POPULARITY_DESC
            ) {
                id
                title {
                    romaji
                    english
                }
                coverImage {
                    extraLarge
                }
            }
        }
    }
    """

    response = requests.post(
        ANILIST_URL,
        json={
            "query": query,
            "variables": {
                "page": page
            }
        },
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "InfinityAnimeBot/1.0"
        },
        timeout=30
    )

    if not response.ok:
        print(response.text)

    response.raise_for_status()

    data = response.json()

    if "errors" in data:
        raise Exception(str(data["errors"]))

    anime_list = data["data"]["Page"]["media"]

    if not anime_list:
        raise Exception("هیچ انیمه‌ای پیدا نشد!")

    return anime_list[0]


# =========================
# ذخیره اطلاعات انیمه
# =========================
def save_anime(anime):
    english = anime["title"].get("english") or ""

    with open("today_anime.txt", "w", encoding="utf-8") as f:
        f.write(str(anime["id"]) + "\n")
        f.write(anime["title"]["romaji"] + "\n")
        f.write(english + "\n")
        f.write(anime["coverImage"]["extraLarge"])


# =========================
# خواندن اطلاعات انیمه
# =========================
def load_anime():
    if not os.path.exists("today_anime.txt"):
        raise Exception("اطلاعات پست صبح پیدا نشد!")

    with open("today_anime.txt", "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    if len(lines) < 4:
        raise Exception("فایل today_anime.txt ناقص است!")

    return {
        "id": lines[0],
        "romaji": lines[1],
        "english": lines[2],
        "image": lines[3]
    }


# =========================
# ارسال عکس به تلگرام
# =========================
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
            "photo": (
                "anime.jpg",
                image_response.content,
                "image/jpeg"
            )
        },
        timeout=30
    )

    response.raise_for_status()

    print("✅ پست با موفقیت ارسال شد!")


# =========================
# پست اول - حدس انیمه
# =========================
def morning_post():

    anime = get_random_anime()

    image = anime["coverImage"]["extraLarge"]

    save_anime(anime)

    caption = """🎭🔥✨ حدس بزن انیمه رو! ✨🔥🎭

🇮🇷 فارسی:

🧩 این انیمه رو می‌شناسی؟ 👀

🤔 اسمش رو حدس بزن و توی کامنت بنویس!

🚫 تقلب ممنوع 😎

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

🧩 Do you know this anime? 👀

🤔 Guess the name and write it in the comments!

🚫 No cheating 😎

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:
https://t.me/InfinityAnimeIR
"""

    send_photo(image, caption)

    print("✅ پست اول ارسال شد!")


# =========================
# پست دوم - جواب
# =========================
def evening_post():

    anime = load_anime()

    name = anime["english"] or anime["romaji"]

    caption = f"""🎯🔥✨ جواب حدس امروز! ✨🔥🎯

🇮🇷 فارسی:

🎬 جواب انیمه امروز:

⭐ {name}

😎 درست حدس زده بودی؟

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

🎬 Today's anime answer:

⭐ {name}

😎 Did you guess it correctly?

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:
https://t.me/InfinityAnimeIR
"""

    send_photo(anime["image"], caption)

    print("✅ پست دوم ارسال شد!")


# =========================
# اجرای ربات
# =========================

if POST_NUMBER == "morning":

    morning_post()

elif POST_NUMBER == "evening":

    evening_post()

else:

    raise Exception(
        "POST_NUMBER نامعتبر است: " + POST_NUMBER
    )
