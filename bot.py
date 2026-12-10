import os
import random
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"
POST_NUMBER = os.environ.get("POST_NUMBER", "morning")

ANILIST_URL = "https://graphql.anilist.co"
DATA_FILE = "today_anime.txt"
HISTORY_FILE = "posted_anime.txt"


def get_used_ids():
    if not os.path.exists(HISTORY_FILE):
        return set()

    with open(HISTORY_FILE, "r", encoding="utf-8") as file:
        return set(file.read().splitlines())


def save_used_id(anime_id):
    with open(HISTORY_FILE, "a", encoding="utf-8") as file:
        file.write(str(anime_id) + "\n")


def get_anime():
    used_ids = get_used_ids()

    for _ in range(30):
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
                "variables": {"page": page}
            },
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        if "errors" in data:
            continue

        anime_list = data["data"]["Page"]["media"]

        if not anime_list:
            continue

        anime = anime_list[0]

        if str(anime["id"]) not in used_ids:
            return anime

    raise Exception("انیمه جدید پیدا نشد!")


def save_today(anime, question_fa, question_en):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        file.write(str(anime["id"]) + "\n")
        file.write(anime["title"]["romaji"] + "\n")
        file.write((anime["title"].get("english") or "") + "\n")
        file.write(anime["coverImage"]["extraLarge"] + "\n")
        file.write(question_fa + "\n")
        file.write(question_en + "\n")


def load_today():
    if not os.path.exists(DATA_FILE):
        raise Exception("اطلاعات چالش امروز پیدا نشد!")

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


def send_poll(question, options):
    url = f"https://api.telegram.org/bot{TOKEN}/sendPoll"

    response = requests.post(
        url,
        data={
            "chat_id": CHANNEL,
            "question": question,
            "options": "[" + ",".join(
                '"' + option.replace('"', '\\"') + '"'
                for option in options
            ) + "]",
            "is_anonymous": "true"
        },
        timeout=30
    )

    if not response.ok:
        print("نظرسنجی ارسال نشد:")
        print(response.text)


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
        "🔥 امتیاز انیمه",
        "🔥 از ۱۰ به این انیمه چه امتیازی میدی؟",
        "🔥 What rating would you give this anime?"
    ),
    (
        "⚔️ مبارزه",
        "⚔️ به نظرت مبارزه‌های این انیمه جذابه؟",
        "⚔️ Do you think the fights are exciting?"
    ),
    (
        "📖 داستان",
        "📖 به نظرت داستان این انیمه جذابه؟",
        "📖 Do you think the story is interesting?"
    ),
    (
        "👑 بهترین شخصیت",
        "👑 به نظرت بهترین شخصیت این انیمه کیه؟",
        "👑 Who is the best character in this anime?"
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
    )
]


def morning_post():
    anime = get_anime()

    title, question_fa, question_en = random.choice(TOPICS)

    save_today(anime, question_fa, question_en)
    save_used_id(anime["id"])

    caption = (
        f"{title} 🔥\n\n"
        "🇮🇷 فارسی\n"
        f"{question_fa}\n\n"
        "💬 نظرت رو کامنت کن!\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "🇬🇧 English\n"
        f"{question_en}\n\n"
        "💬 Tell us your opinion!\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "⚔️✨ Infinity Anime ✨⚔️\n"
        "📢 @InfinityAnimeIR"
    )

    send_photo(anime["coverImage"]["extraLarge"], caption)


def interactive_post():
    anime = get_anime()

    english = anime["title"].get("english") or anime["title"]["romaji"]

    caption = (
        "🔥⚔️ انتخاب سخت امروز! ⚔️🔥\n\n"
        "🇮🇷 اگر این انیمه رو دیده‌ای، نظرت رو بگو!\n\n"
        f"🎬 {anime['title']['romaji']}\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "🇬🇧 If you've watched this anime, tell us what you think!\n\n"
        f"🎬 {english}\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "⚔️✨ Infinity Anime ✨⚔️\n"
        "📢 @InfinityAnimeIR"
    )

    send_photo(anime["coverImage"]["extraLarge"], caption)

    send_poll(
        "🔥 این انیمه چطوره؟ / What do you think?",
        [
            "😍 عالیه! / Amazing!",
            "🔥 خوبه / Good",
            "🙂 معمولیه / Average",
            "❌ دوست ندارم / Don't like it"
        ]
    )


def evening_post():
    lines = load_today()

    romaji = lines[1]
    english = lines[2] or romaji
    image_url = lines[3]
    question_fa = lines[4]
    question_en = lines[5]

    caption = (
        "🎯🔥 جواب چالش امروز! 🔥🎯\n\n"
        "🇮🇷 فارسی\n"
        f"❓ {question_fa}\n\n"
        f"✅ جواب: {romaji}\n\n"
        "😎 درست حدس زدی؟\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "🇬🇧 English\n"
        f"❓ {question_en}\n\n"
        f"✅ Answer: {english}\n\n"
        "😎 Did you guess correctly?\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "⚔️✨ Infinity Anime ✨⚔️\n"
        "📢 @InfinityAnimeIR"
    )

    send_photo(image_url, caption)


if POST_NUMBER == "morning":
    morning_post()

elif POST_NUMBER == "interactive":
    interactive_post()

elif POST_NUMBER == "evening":
    evening_post()

else:
    raise Exception("POST_NUMBER نامعتبر است: " + POST_NUMBER)
