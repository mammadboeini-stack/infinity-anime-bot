import os
import random
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"
POST_NUMBER = os.environ.get("POST_NUMBER", "morning")

ANILIST_URL = "https://graphql.anilist.co"
DATA_FILE = "today_anime.txt"


TOPICS = [
    "guess_anime",
    "guess_character",
    "anime_power",
    "best_character",
    "guess_from_clue",
    "hero_or_villain",
    "anime_world",
    "main_character",
    "strongest_character",
    "most_popular",
    "funny_character",
    "smart_character",
    "best_fight",
    "best_friend",
    "best_story",
    "best_animation",
    "anime_genre",
    "guess_from_emoji",
    "old_or_new",
    "anime_fact",
    "character_role",
    "anime_mystery",
    "favorite_character",
    "anime_challenge",
    "guess_the_name",
    "anime_trivia",
    "who_is_this",
    "anime_choice",
    "hidden_clue",
    "daily_anime"
]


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
                genres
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

    response.raise_for_status()

    data = response.json()

    if "errors" in data:
        raise Exception(str(data["errors"]))

    anime_list = data["data"]["Page"]["media"]

    if not anime_list:
        raise Exception("No anime found!")

    return anime_list[0]


def save_today(anime, topic):
    english = anime["title"].get("english") or ""

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        file.write(str(anime["id"]) + "\n")
        file.write(anime["title"]["romaji"] + "\n")
        file.write(english + "\n")
        file.write(anime["coverImage"]["extraLarge"] + "\n")
        file.write(topic + "\n")


def load_today():
    if not os.path.exists(DATA_FILE):
        raise Exception("اطلاعات پست اول پیدا نشد!")

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        lines = file.read().splitlines()

    if len(lines) < 5:
        raise Exception("فایل اطلاعات امروز ناقص است!")

    return {
        "id": lines[0],
        "romaji": lines[1],
        "english": lines[2],
        "image": lines[3],
        "topic": lines[4]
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


def make_morning_post(anime, topic):
    name = anime["title"]["english"] or anime["title"]["romaji"]

    posts = {
        "guess_anime": f"""🎭🔥✨ حدس بزن انیمه رو! ✨🔥🎭

🇮🇷 فارسی:
🧩 این انیمه رو می‌شناسی؟ 👀
اسمش رو حدس بزن!

🇬🇧 English:
🧩 Do you know this anime? 👀
Guess its name!

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "guess_character": f"""👤🔥✨ حدس بزن شخصیت رو! ✨🔥👤

🇮🇷 فارسی:
🤔 این شخصیت مربوط به کدوم انیمه است؟

🇬🇧 English:
🤔 Which anime is this character from?

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "anime_power": f"""💥⚔️✨ قدرت این شخصیت چقدره؟ ✨⚔️💥

🇮🇷 فارسی:
🔥 به نظرت این شخصیت چقدر قدرتمنده؟

🇬🇧 English:
🔥 How powerful do you think this character is?

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "best_character": f"""🏆👑✨ بهترین شخصیت کیه؟ ✨👑🏆

🇮🇷 فارسی:
⭐ به نظرت شخصیت اصلی این انیمه جزو بهترین‌هاست؟

🇬🇧 English:
⭐ Do you think this anime has one of the best characters?

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "guess_from_clue": f"""🕵️‍♂️🔎✨ حدس بزن! ✨🔎🕵️‍♂️

🇮🇷 فارسی:
🔐 سرنخ امروز:
این انیمه یکی از آثار شناخته‌شده دنیای انیمه است!

حدس بزن کدومه 👀

🇬🇧 English:
🔐 Today's clue:
This is a well-known anime!

Can you guess it? 👀

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "hero_or_villain": f"""🦸‍♂️😈✨ قهرمان یا شرور؟ ✨😈🦸‍♂️

🇮🇷 فارسی:
این انیمه بیشتر قهرمانیه یا فضای شرورانه داره؟ 👀

🇬🇧 English:
Is this anime more about heroes or villains? 👀

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "anime_world": f"""🌌🔥✨ وارد دنیای این انیمه میشی؟ ✨🔥🌌

🇮🇷 فارسی:
اگر می‌توانستی وارد دنیای این انیمه بشی، می‌رفتی؟ 😎

🇬🇧 English:
If you could enter this anime's world, would you? 😎

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "main_character": f"""⭐🎬✨ شخصیت اصلی! ✨🎬⭐

🇮🇷 فارسی:
به نظرت شخصیت اصلی این انیمه جذابه؟ 👀

🇬🇧 English:
Do you think the main character is interesting? 👀

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "strongest_character": f"""💪🔥✨ قوی‌ترین شخصیت! ✨🔥💪

🇮🇷 فارسی:
به نظرت قوی‌ترین شخصیت این انیمه کیه؟

🇬🇧 English:
Who do you think is the strongest character?

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "most_popular": f"""🌟📊✨ چقدر محبوبه؟ ✨📊🌟

🇮🇷 فارسی:
فکر می‌کنی این انیمه بین طرفدارها محبوبه؟

🇬🇧 English:
Do you think this anime is popular among fans?

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "funny_character": f"""😂🔥✨ شخصیت بامزه! ✨🔥😂

🇮🇷 فارسی:
به نظرت این انیمه شخصیت بامزه‌ای داره؟ 😂

🇬🇧 English:
Do you think this anime has a funny character? 😂

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "smart_character": f"""🧠🔥✨ شخصیت باهوش! ✨🔥🧠

🇮🇷 فارسی:
به نظرت شخصیت‌های این انیمه باهوشن؟

🇬🇧 English:
Do you think the characters are intelligent?

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "best_fight": f"""⚔️💥✨ بهترین مبارزه! ✨💥⚔️

🇮🇷 فارسی:
به نظرت این انیمه مبارزه‌های خوبی داره؟

🇬🇧 English:
Do you think this anime has great fights?

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "best_friend": f"""🤝🔥✨ بهترین رفیق! ✨🔥🤝

🇮🇷 فارسی:
کدوم شخصیت می‌تونه بهترین دوست قهرمان باشه؟

🇬🇧 English:
Which character could be the hero's best friend?

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "best_story": f"""📖🔥✨ داستان چطوره؟ ✨🔥📖

🇮🇷 فارسی:
به نظرت داستان این انیمه جذابه؟

🇬🇧 English:
Do you think this anime has a good story?

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "best_animation": f"""🎨✨🔥 کیفیت انیمیشن! 🔥✨🎨

🇮🇷 فارسی:
به نظرت انیمیشن این اثر خوبه؟

🇬🇧 English:
Do you think the animation looks good?

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "anime_genre": f"""🎬🔥✨ ژانر رو حدس بزن! ✨🔥🎬

🇮🇷 فارسی:
🤔 فکر می‌کنی این انیمه چه ژانری داره؟

🇬🇧 English:
🤔 What genre do you think this anime is?

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR""",

        "guess_from_emoji": f"""😎🔥✨ حدس با ایموجی! ✨🔥😎

🇮🇷 فارسی:
🎭 این عکس چه انیمه‌ای رو به یادت میاره؟

🇬🇧 English:
🎭 What anime does this picture remind you of?

🌟━━━━━━━━━━━━🌟
⚔️ Infinity Anime ⚔️
📢 https://t.me/InfinityAnimeIR"""
    }

    return posts.get(topic, posts["guess_anime"])


def morning_post():
    anime = get_random_anime()

    topic = random.choice(TOPICS)

    save_today(anime, topic)

    caption = make_morning_post(anime, topic)

    send_photo(
        anime["coverImage"]["extraLarge"],
        caption
    )

    print("✅ پست اول ارسال شد!")


def evening_post():
    anime = load_today()

    name = anime["english"] or anime["romaji"]

    caption = f"""🎯🔥✨ جواب پست امروز! ✨🔥🎯

🇮🇷 فارسی:

🎬 جواب امروز:

⭐ {name}

😎 حالا بگو درست حدس زده بودی یا نه!

🇬🇧 English:

🎬 Today's answer:

⭐ {name}

😎 Did you guess it correctly?

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال:
https://t.me/InfinityAnimeIR
"""

    send_photo(
        anime["image"],
        caption
    )

    print("✅ پست دوم ارسال شد!")


if POST_NUMBER == "morning":
    morning_post()

elif POST_NUMBER == "evening":
    evening_post()

else:
    raise Exception(
        "POST_NUMBER نامعتبر است: " + POST_NUMBER
    )
