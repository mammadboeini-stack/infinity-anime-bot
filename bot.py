import os
import random
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"
POST_NUMBER = os.environ.get("POST_NUMBER", "morning")

ANILIST_URL = "https://graphql.anilist.co"


# =========================
# پیدا کردن یک انیمه
# =========================
def get_random_anime():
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
        print(response.text)

    response.raise_for_status()

    data = response.json()

    if "errors" in data:
        raise Exception(f"AniList error: {data['errors']}")

    anime_list = data["data"]["Page"]["media"]

    if not anime_list:
        raise Exception("هیچ انیمه‌ای پیدا نشد!")

    return anime_list[0]


# =========================
# ذخیره انیمه امروز
# =========================
def save_anime(anime):
    english = anime["title"].get("english") or ""

    with open("today_anime.txt", "w", encoding="utf-8") as file:
        file.write(str(anime["id"]) + "\n")
        file.write(anime["title"]["romaji"] + "\n")
        file.write(english + "\n")
        file.write(anime["coverImage"]["extraLarge"])


# =========================
# خواندن انیمه امروز
# =========================
def load_anime():
    if not os.path.exists("today_anime.txt"):
        raise Exception("اطلاعات پست صبح پیدا نشد!")

    with open("today
