import os
import random
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"
POST_NUMBER = os.environ.get("POST_NUMBER", "morning")

ANILIST_URL = "https://graphql.anilist.co"


def get_random_anime():
    # یک صفحه تصادفی از انیمه‌ها انتخاب می‌کنیم
    page_number = random.randint(1, 100)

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
                "page": page_number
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
        print("AniList response:")
        print(response.text)

    response.raise_for_status()

    data = response.json()

    if "errors" in data:
        raise Exception(f"AniList error: {data['errors']}")

    media = data["data"]["Page"]["media"]

    if not media:
        raise Exception("هیچ انیمه‌ای پیدا نشد!")

    return media[0]


def save_anime(anime):
    english = anime["title"].get("english") or ""

    with open("today_anime.txt", "w", encoding="utf-8") as f:
        f.write(str(anime["id"]) + "\n")
        f.write(anime["title"]["romaji"] + "\n")
        f.write(english + "\n")
        f.write(anime["coverImage"]["extraLarge"])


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


def morning_post():
    anime = get_random_anime()

    romaji = anime["title"]["romaji"]
    image = anime["coverImage"]["extraLarge"]

    save_anime(anime)

    caption = f"""🎭🔥 GUESS THE ANIME!

🇮🇷 فارسی:
این انیمه رو می‌شناسی؟ 👀

اسمش رو حدس بزن و توی کامنت بنویس! 😎

🇬🇧 English:
Do you know this anime? 👀

Guess the name and write it in the comments! 😎

⚔️ Infinity Anime ⚔️"""

    send_photo(image, caption)

    print(f"✅ پست اول ارسال شد: {romaji}")


def evening_post():
    anime = load_anime()

    english = anime["english"] or anime["romaji"]

    caption = f"""🎯🔥 ANSWER!

🇮🇷 جواب:
انیمه‌ای که امروز صبح دیدید:

🎬 {english}

🇬🇧 Answer:
The anime from this morning is:

🎬 {english}

⚔️ Infinity Anime ⚔️"""

    send_photo(anime["image"], caption)

    print(f"✅ پست دوم ارسال شد: {english}")


if POST_NUMBER == "morning":
    morning_post()

elif POST_NUMBER == "evening":
    evening_post()

else:
    raise Exception(f"POST_NUMBER نامعتبر است: {POST_NUMBER}")
