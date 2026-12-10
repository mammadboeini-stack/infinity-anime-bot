import os
import random
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"
POST_NUMBER = os.environ.get("POST_NUMBER", "morning")

ANILIST_URL = "https://graphql.anilist.co"
DATA_FILE = "today_anime.txt"


# =====================================
# پیدا کردن انیمه از AniList
# =====================================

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

    response.raise_for_status()

    data = response.json()

    if "errors" in data:
        raise Exception(str(data["errors"]))

    anime_list = data["data"]["Page"]["media"]

    if not anime_list:
        raise Exception("هیچ انیمه‌ای پیدا نشد!")

    return anime_list[0]


# =====================================
# ذخیره اطلاعات انیمه امروز
# =====================================

def save_today(anime, topic):

    english = anime["title"].get("english") or ""
    romaji = anime["title"]["romaji"]
    image = anime["coverImage"]["extraLarge"]

    with open(DATA_FILE, "w", encoding="utf-8") as file:

        file.write(str(anime["id"]) + "\n")
        file.write(romaji + "\n")
        file.write(english + "\n")
        file.write(image + "\n")
        file.write(topic + "\n")


# =====================================
# خواندن اطلاعات انیمه
# =====================================

def load_today():

    if not os.path.exists(DATA_FILE):
        raise Exception(
            "اطلاعات پست اول پیدا نشد!"
        )

    with open(DATA_FILE, "r", encoding="utf-8") as file:

        lines = file.read().splitlines()

    if len(lines) < 5:
        raise Exception(
            "فایل today_anime.txt ناقص است!"
        )

    return {
        "id": lines[0],
        "romaji": lines[1],
        "english": lines[2],
        "image": lines[3],
        "topic": lines[4]
    }


# =====================================
# ارسال عکس و متن به تلگرام
# =====================================

def send_photo(image_url, caption):

    image_response = requests.get(
        image_url,
        headers={
            "User-Agent": "InfinityAnimeBot/1.0"
        },
        timeout=30
    )

    image_response.raise_for_status()

    telegram_url = (
        f"https://api.telegram.org/bot{TOKEN}/sendPhoto"
    )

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

    print(
        "✅ عکس و متن با موفقیت ارسال شد!"
    )


# =====================================
# موضوعات مختلف
# =====================================

TOPICS = [

    "guess_anime",
    "guess_character",
    "strongest_character",
    "best_character",
    "guess_from_clue",
    "hero_or_villain",
    "anime_world",
    "main_character",
    "best_fight",
    "funny_character",
    "smart_character",
    "best_story",
    "best_animation",
    "anime_genre",
    "anime_fact",
    "anime_choice",
    "anime_challenge",
    "anime_mystery",
    "daily_anime"

]


# =====================================
# ساخت پست اول
# =====================================

def create_morning_caption(topic):

    captions = {

        "guess_anime": """
🎭🔥✨ حدس بزن انیمه رو! ✨🔥🎭

🇮🇷 فارسی:

🧩 این انیمه رو می‌شناسی؟ 👀

🤔 اسمش رو حدس بزن و در کامنت بنویس!

🚫 تقلب ممنوع 😎

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

🧩 Do you know this anime? 👀

🤔 Guess the anime name!

🚫 No cheating 😎

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:

https://t.me/InfinityAnimeIR
""",

        "guess_character": """
👤🔥✨ حدس بزن شخصیت رو! ✨🔥👤

🇮🇷 فارسی:

🤔 این شخصیت مربوط به کدوم انیمه است؟

💬 جواب رو در کامنت بنویس!

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

🤔 Which anime is this character from?

💬 Write your answer in the comments!

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:

https://t.me/InfinityAnimeIR
""",

        "strongest_character": """
💪🔥✨ قوی‌ترین شخصیت کیه؟ ✨🔥💪

🇮🇷 فارسی:

⚔️ به نظرت قوی‌ترین شخصیت این انیمه کیه؟

💬 نظرت رو بنویس!

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

⚔️ Who do you think is the strongest character?

💬 Tell us your opinion!

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:

https://t.me/InfinityAnimeIR
""",

        "best_character": """
👑🔥✨ بهترین شخصیت! ✨🔥👑

🇮🇷 فارسی:

⭐ به نظرت بهترین شخصیت این انیمه کیه؟

💬 اسمش رو کامنت کن!

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

⭐ Who is the best character in this anime?

💬 Comment the name!

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:

https://t.me/InfinityAnimeIR
""",

        "guess_from_clue": """
🕵️‍♂️🔎✨ حدس بزن! ✨🔎🕵️‍♂️

🇮🇷 فارسی:

🔐 سرنخ امروز:

این انیمه بین طرفداران خیلی شناخته شده است! 👀

🤔 حدس می‌زنی کدوم انیمه است؟

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

🔐 Today's clue:

This anime is well known among fans! 👀

🤔 Can you guess it?

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:

https://t.me/InfinityAnimeIR
""",

        "hero_or_villain": """
🦸‍♂️😈✨ قهرمان یا شرور؟ ✨😈🦸‍♂️

🇮🇷 فارسی:

🔥 به نظرت این انیمه بیشتر قهرمان داره یا شرور؟

💬 نظرت رو بگو!

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

🔥 Is this anime more about heroes or villains?

💬 Tell us what you think!

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:

https://t.me/InfinityAnimeIR
""",

        "anime_world": """
🌌🔥✨ دنیای انیمه! ✨🔥🌌

🇮🇷 فارسی:

🌍 اگر می‌توانستی وارد دنیای این انیمه بشی، می‌رفتی؟ 😎

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

🌍 If you could enter this anime's world, would you? 😎

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:

https://t.me/InfinityAnimeIR
""",

        "main_character": """
⭐🎬✨ شخصیت اصلی! ✨🎬⭐

🇮🇷 فارسی:

🔥 به نظرت شخصیت اصلی این انیمه جذابه؟

💬 نظرت رو بنویس!

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

🔥 Do you think the main character is interesting?

💬 Tell us your opinion!

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:

https://t.me/InfinityAnimeIR
""",

        "best_fight": """
⚔️💥✨ بهترین مبارزه! ✨💥⚔️

🇮🇷 فارسی:

🔥 به نظرت این انیمه مبارزه‌های خوبی داره؟

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

🔥 Do you think this anime has great fights?

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:

https://t.me/InfinityAnimeIR
""",

        "funny_character": """
😂🔥✨ شخصیت بامزه! ✨🔥😂

🇮🇷 فارسی:

🤣 به نظرت این انیمه شخصیت بامزه‌ای داره؟

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

🤣 Do you think this anime has a funny character?

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:

https://t.me/InfinityAnimeIR
""",

        "smart_character": """
🧠🔥✨ شخصیت باهوش! ✨🔥🧠

🇮🇷 فارسی:

🧠 به نظرت شخصیت‌های این انیمه باهوشن؟

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

🧠 Do you think the characters are intelligent?

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:

https://t.me/InfinityAnimeIR
""",

        "best_story": """
📖🔥✨ داستان انیمه! ✨🔥📖

🇮🇷 فارسی:

📚 به نظرت داستان این انیمه جذابه؟

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

📚 Do you think this anime has a good story?

🌟━━━━━━━━━━━━🌟

⚔️✨ Infinity Anime ✨⚔️

📢 کانال ما:

https://t.me/InfinityAnimeIR
""",

        "best_animation": """
🎨🔥✨ کیفیت انیمیشن! ✨🔥🎨

🇮🇷 فارسی:

🎬 به نظرت کیفیت انیمیشن این اثر خوبه؟

🌟━━━━━━━━━━━━🌟

🇬🇧 English:

🎬 Do you think the animation looks good?

🌟━━━━━━━━━━━━🌟
