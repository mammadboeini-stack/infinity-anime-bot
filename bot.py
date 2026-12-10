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
        media(type: ANIME, isAdult: false, sort: POPULARITY_DESC) {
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

    r = requests.post(
        ANILIST_URL,
        json={
            "query": query,
            "variables": {"page": page}
        },
        timeout=30
    )

    r.raise_for_status()

    data = r.json()

    if "errors" in data:
        raise Exception(str(data["errors"]))

    return data["data"]["Page"]["media"][0]


def save_anime(anime, topic):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        f.write(str(anime["id"]) + "\n")
        f.write(anime["title"]["romaji"] + "\n")
        f.write((anime["title"].get("english") or "") + "\n")
        f.write(anime["coverImage"]["extraLarge"] + "\n")
        f.write(topic + "\n")


def load_anime():
    if not os.path.exists(DATA_FILE):
        raise Exception("اطلاعات پست اول پیدا نشد!")

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    if len(lines) < 5:
        raise Exception("اطلاعات امروز ناقص است!")

    return lines


def send(image_url, caption):
    img = requests.get(image_url, timeout=30)
    img.raise_for_status()

    url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"

    r = requests.post(
        url,
        data={
            "chat_id": CHANNEL,
            "caption": caption
        },
        files={
            "photo": ("anime.jpg", img.content)
        },
        timeout=30
    )

    r.raise_for_status()


TOPICS = [
    (
        "🎭 حدس انیمه",
        "🧩 این انیمه رو می‌شناسی؟ اسمش رو حدس بزن!"
    ),
    (
        "👤 حدس شخصیت",
        "🤔 این شخصیت مربوط به کدوم انیمه است؟"
    ),
    (
        "⚔️ قوی‌ترین شخصیت",
        "💪 به نظرت قوی‌ترین شخصیت این انیمه کیه؟"
    ),
    (
        "😂 شخصیت بامزه",
        "🤣 به نظرت این انیمه شخصیت بامزه‌ای داره؟"
    ),
    (
        "🧠 شخصیت باهوش",
        "🧠 به نظرت شخصیت‌های این انیمه باهوشن؟"
    ),
    (
        "🔥 بهترین مبارزه",
        "⚔️ به نظرت این انیمه مبارزه‌های خوبی داره؟"
    ),
    (
        "📖 داستان انیمه",
        "📚 به نظرت داستان این انیمه جذابه؟"
    ),
    (
        "🎨 کیفیت انیمیشن",
        "✨ به نظرت کیفیت انیمیشن این اثر خوبه؟"
    ),
    (
        "🦸 قهرمان یا شرور",
        "😈 این انیمه بیشتر درباره قهرمان‌هاست یا شرورها؟"
    ),
    (
        "🌌 دنیای انیمه",
        "🌍 اگر می‌توانستی وارد دنیای این انیمه بشی، می‌رفتی؟"
    )
]


def morning_post():
    anime = get_anime()

    topic_title, question = random.choice(TOPICS)

    save_anime(anime, question)

    caption = (
        f"{topic_title} 🔥\n\n"
        "🇮🇷 فارسی:\n"
        f"{question}\n\n"
        "💬 جوابت رو در کامنت بنویس!\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "🇬🇧 English:\n"
        f"{question}\n\n"
        "💬 Write your answer in the comments!\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "⚔️✨ Infinity Anime ✨⚔️\n"
        "📢 https://t.me/InfinityAnimeIR"
    )

    send(
        anime["coverImage"]["extraLarge"],
        caption
    )

    print("پست اول ارسال شد!")


def evening_post():
    lines = load_anime()

    romaji = lines[1]
    english = lines[2]

    if not english:
        english = romaji

    question = lines[4]

    caption = (
        "🎯🔥 جواب پست امروز! 🔥🎯\n\n"
        "🇮🇷 فارسی:\n"
        f"❓ سؤال امروز:\n{question}\n\n"
        f"✅ جواب: {romaji}\n\n"
        "😎 درست حدس زده بودی؟\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "🇬🇧 English:\n"
        f"❓ Today's question:\n{question}\n\n"
        f"✅ Answer: {english}\n\n"
        "😎 Did you guess it correctly?\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "⚔️✨ Infinity Anime ✨⚔️\n"
        "📢 https://t.me/InfinityAnimeIR"
    )

    send(
        lines[3],
        caption
    )

    print("پست دوم ارسال شد!")


if POST_NUMBER == "morning":
    morning_post()
elif POST_NUMBER == "evening":
    evening_post()
else:
    raise Exception(
        "POST_NUMBER نامعتبر است: " + POST_NUMBER
)
