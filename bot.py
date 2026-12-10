import os
import random
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"
POST_NUMBER = os.environ.get("POST_NUMBER", "morning")

ANILIST_URL = "https://graphql.anilist.co"
DATA_FILE = "today_anime.txt"


def get_anime():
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
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    if "errors" in data:
        raise Exception(str(data["errors"]))

    anime_list = data["data"]["Page"]["media"]

    if not anime_list:
        raise Exception("انیمه پیدا نشد!")

    return anime_list[0]


def save_anime(anime, topic_fa, topic_en):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        file.write(str(anime["id"]) + "\n")
        file.write(anime["title"]["romaji"] + "\n")
        file.write((anime["title"].get("english") or "") + "\n")
        file.write(anime["coverImage"]["extraLarge"] + "\n")
        file.write(topic_fa + "\n")
        file.write(topic_en + "\n")


def load_anime():
    if not os.path.exists(DATA_FILE):
        raise Exception("اطلاعات پست اول پیدا نشد!")

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        lines = file.read().splitlines()

    if len(lines) < 6:
        raise Exception("اطلاعات امروز ناقص است!")

    return lines


def send_photo(image_url, caption):
    image = requests.get(image_url, timeout=30)
    image.raise_for_status()

    url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"

    response = requests.post(
        url,
        data={
            "chat_id": CHANNEL,
            "caption": caption
        },
        files={
            "photo": ("anime.jpg", image.content)
        },
        timeout=30
    )

    response.raise_for_status()


TOPICS = [
    (
        "🧩 حدس انیمه",
        "🧩 اسم این انیمه رو می‌تونی حدس بزنی؟",
        "🧩 Can you guess the name of this anime?"
    ),
    (
        "👤 حدس شخصیت",
        "👤 این شخصیت مربوط به کدوم انیمه است؟",
        "👤 Which anime is this character from?"
    ),
    (
        "⚔️ شخصیت قدرتمند",
        "⚔️ به نظرت شخصیت‌های این انیمه قدرتمندن؟",
        "⚔️ Do you think the characters in this anime are powerful?"
    ),
    (
        "🔥 امتیاز انیمه",
        "🔥 از ۱۰ به این انیمه چه امتیازی میدی؟",
        "🔥 What rating would you give this anime out of 10?"
    ),
    (
        "😂 شخصیت بامزه",
        "😂 به نظرت این انیمه شخصیت بامزه‌ای داره؟",
        "😂 Do you think this anime has funny characters?"
    ),
    (
        "🧠 شخصیت باهوش",
        "🧠 به نظرت شخصیت اصلی این انیمه باهوشه؟",
        "🧠 Do you think the main character is smart?"
    ),
    (
        "⚔️ مبارزه",
        "⚔️ به نظرت مبارزه‌های این انیمه جذابه؟",
        "⚔️ Do you think the fights in this anime are exciting?"
    ),
    (
        "📖 داستان",
        "📖 به نظرت داستان این انیمه جذابه؟",
        "📖 Do you think the story of this anime is interesting?"
    ),
    (
        "🎨 انیمیشن",
        "🎨 کیفیت انیمیشن این اثر رو چطور می‌بینی؟",
        "🎨 What do you think about the animation quality?"
    ),
    (
        "😈 قهرمان یا شرور",
        "😈 این انیمه بیشتر قهرمان داره یا شرور؟",
        "😈 Does this anime have more heroes or villains?"
    ),
    (
        "🌌 دنیای انیمه",
        "🌌 اگر می‌توانستی وارد دنیای این انیمه بشی، می‌رفتی؟",
        "🌌 If you could enter this anime's world, would you?"
    ),
    (
        "❤️ محبوبیت",
        "❤️ به نظرت این انیمه ارزش دیدن داره؟",
        "❤️ Do you think this anime is worth watching?"
    ),
    (
        "👑 بهترین شخصیت",
        "👑 به نظرت بهترین شخصیت این انیمه کیه؟",
        "👑 Who do you think is the best character?"
    ),
    (
        "🔥 قدرت",
        "🔥 اگر قدرت یکی از شخصیت‌های این انیمه رو داشتی، کدوم رو انتخاب می‌کردی؟",
        "🔥 If you could have one character's power, which would you choose?"
    ),
    (
        "🎬 پیشنهاد",
        "🎬 این انیمه رو به یک دوست پیشنهاد می‌کنی؟",
        "🎬 Would you recommend this anime to a friend?"
    )
]


def morning_post():
    anime = get_anime()

    topic_title, question_fa, question_en = random.choice(TOPICS)

    save_anime(
        anime,
        question_fa,
        question_en
    )

    caption = (
        f"{topic_title} 🔥\n\n"
        "🇮🇷 فارسی\n"
        f"{question_fa}\n\n"
        "💬 نظرت رو کامنت کن!\n"
        "❤️ اگر خوشت اومد، پست رو لایک کن.\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "🇬🇧 English\n"
        f"{question_en}\n\n"
        "💬 Tell us your opinion in the comments!\n"
        "❤️ Like the post if you enjoyed it.\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "⚔️✨ Infinity Anime ✨⚔️\n"
        "📢 @InfinityAnimeIR"
    )

    send_photo(
        anime["coverImage"]["extraLarge"],
        caption
    )

    print("پست اول با موفقیت ارسال شد!")


def evening_post():
    lines = load_anime()

    romaji = lines[1]
    english = lines[2]

    if not english:
        english = romaji

    image_url = lines[3]
    question_fa = lines[4]
    question_en = lines[5]

    caption = (
        "🎯🔥 جواب پست امروز! 🔥🎯\n\n"
        "🇮🇷 فارسی\n"
        f"❓ سؤال:\n{question_fa}\n\n"
        f"✅ جواب: {romaji}\n\n"
        "😎 درست حدس زدی؟\n"
        "❤️ نظرت رو برامون بنویس!\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "🇬🇧 English\n"
        f"❓ Question:\n{question_en}\n\n"
        f"✅ Answer: {english}\n\n"
        "😎 Did you guess correctly?\n"
        "❤️ Tell us your opinion!\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "⚔️✨ Infinity Anime ✨⚔️\n"
        "📢 @InfinityAnimeIR"
    )

    send_photo(
        image_url,
        caption
    )

    print("پست دوم با موفقیت ارسال شد!")


if POST_NUMBER == "morning":
    morning_post()

elif POST_NUMBER == "evening":
    evening_post()

else:
    raise Exception(
        "POST_NUMBER نامعتبر است: " + POST_NUMBER
)
