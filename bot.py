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

    with open("today
