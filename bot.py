import os
import random
import json
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"
POST_NUMBER = os.environ.get("POST_NUMBER", "morning")

ANILIST_URL = "https://graphql.anilist.co"
DATA_FILE = "today_anime.txt"
HISTORY_FILE = "posted_anime.txt"


# -----------------------------
# تاریخچه انیمه‌های استفاده‌شده
# -----------------------------

def get_used_ids():
    if not os.path.exists(HISTORY_FILE):
        return set()

    with open(HISTORY_FILE, "r", encoding="utf-8") as file:
        return set(file.read().splitlines())


def save_used_id(anime_id):
    with open(HISTORY_FILE, "a", encoding="utf-8") as file:
        file.write(str(anime_id) + "\n")


# -----------------------------
# گرفتن انیمه از AniList
# -----------------------------

def get_anime():
    used_ids = get_used_ids()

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

    for _ in range(50):
        page = random.randint(1, 100)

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
            continue

        anime_list = data["data"]["Page"]["media"]

        if not anime_list:
            continue

        anime = anime_list[0]

        if str(anime["id"]) not in used_ids:
            return anime

    raise Exception("انیمه جدید پیدا نشد!")


# -----------------------------
# ذخیره اطلاعات امروز
# -----------------------------

def save_today(anime, topic_type, question_fa, question_en):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        file.write(str(anime["id"]) + "\n")
        file.write(anime["title"]["romaji"] + "\n")
        file.write((anime["title"].get("english") or "") + "\n")
        file.write(anime["coverImage"]["extraLarge"] + "\n")
        file.write(topic_type + "\n")
        file.write(question_fa + "\n")
        file.write(question_en + "\n")


def load_today():
    if not os.path.exists(DATA_FILE):
        raise Exception("اطلاعات پست صبح پیدا نشد!")

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        lines = file.read().splitlines()

    if len(lines) < 7:
        raise Exception("اطلاعات امروز ناقص است!")

    return lines


# -----------------------------
# ارسال عکس
# -----------------------------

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


# -----------------------------
# ارسال نظرسنجی
# -----------------------------

def send_poll(question, options):
    url = f"https://api.telegram.org/bot{TOKEN}/sendPoll"

    response = requests.post(
        url,
        data={
            "chat_id": CHANNEL,
            "question": question,
            "options": json.dumps(options, ensure_ascii=False),
            "is_anonymous": "true"
        },
        timeout=30
    )

    if not response.ok:
        print("نظرسنجی ارسال نشد:")
        print(response.text)


# -----------------------------
# موضوعات
# type:
# guess = جواب مشخص
# opinion = نظر شخصی
# -----------------------------

TOPICS = [

    (
        "guess",
        "🧩 حدس انیمه",
        "🧩 اسم این انیمه رو می‌تونی حدس بزنی؟",
        "🧩 Can you guess the name of this anime?"
    ),

    (
        "opinion",
        "🔥 جذابیت انیمه",
        "🔥 به نظرت این انیمه جذابه؟",
        "🔥 Do you think this anime is interesting?"
    ),

    (
        "opinion",
        "⭐ امتیاز انیمه",
        "⭐ از ۱۰ به این انیمه چه امتیازی میدی؟",
        "⭐ What rating would you give this anime out of 10?"
    ),

    (
        "opinion",
        "👑 بهترین شخصیت",
        "👑 به نظرت بهترین شخصیت این انیمه کیه؟",
        "👑 Who do you think is the best character in this anime?"
    ),

    (
        "opinion",
        "⚔️ مبارزه‌ها",
        "⚔️ به نظرت مبارزه‌های این انیمه جذابه؟",
        "⚔️ Do you think the fights in this anime are exciting?"
    ),

    (
        "opinion",
        "📖 داستان",
        "📖 به نظرت داستان این انیمه چطوره؟",
        "📖 What do you think about the story of this anime?"
    ),

    (
        "opinion",
        "😈 شخصیت شرور",
        "😈 به نظرت شخصیت شرور این انیمه خوب طراحی شده؟",
        "😈 Do you think the villain of this anime is well designed?"
    ),

    (
        "opinion",
        "🌌 دنیای انیمه",
        "🌌 اگر می‌توانستی وارد دنیای این انیمه بشی، می‌رفتی؟",
        "🌌 If you could enter this anime's world, would you?"
    )
]


# -----------------------------
# پست صبح
# -----------------------------

def morning_post():

    anime = get_anime()

    topic_type, title, question_fa, question_en = random.choice(TOPICS)

    save_today(
        anime,
        topic_type,
        question_fa,
        question_en
    )

    save_used_id(anime["id"])

    caption = (
        f"{title} 🔥\n\n"

        "🇮🇷 فارسی\n"
        f"❓ {question_fa}\n\n"
        "💬 نظرت رو کامنت کن!\n\n"

        "━━━━━━━━━━━━━━\n\n"

        "🇬🇧 English\n"
        f"❓ {question_en}\n\n"
        "💬 Tell us your opinion!\n\n"

        "━━━━━━━━━━━━━━\n\n"

        "⚔️✨ Infinity Anime ✨⚔️\n"
        "📢 @InfinityAnimeIR"
    )

    send_photo(
        anime["coverImage"]["extraLarge"],
        caption
    )


# -----------------------------
# پست ظهر
# -----------------------------

def interactive_post():

    lines = load_today()

    romaji = lines[1]
    english = lines[2] or romaji
    image_url = lines[3]
    topic_type = lines[4]

    if topic_type == "guess":

        caption = (
            "🔥🧩 ادامه چالش صبح! 🧩🔥\n\n"

            "🇮🇷 فارسی\n"
            "🤔 هنوز حدست رو داری؟\n"
            "اسم انیمه رو در کامنت بنویس!\n\n"

            "🇬🇧 English\n"
            "🤔 Still have a guess?\n"
            "Write the anime name in the comments!\n\n"

            "━━━━━━━━━━━━━━\n\n"

            "⚔️✨ Infinity Anime ✨⚔️\n"
            "📢 @InfinityAnimeIR"
        )

        send_photo(image_url, caption)

        send_poll(
            "🤔 حدست چیه؟ / What's your guess?",
            [
                "🤔 گزینه اول / Option 1",
                "🔥 گزینه دوم / Option 2",
                "😎 گزینه سوم / Option 3",
                "👀 گزینه چهارم / Option 4"
            ]
        )

    else:

        caption = (
            "🔥💬 نظر شما مهمه! 💬🔥\n\n"

            "🇮🇷 فارسی\n"
            "این انیمه رو دیدی؟\n"
            "نظرت درباره‌ش چیه؟ 👀\n\n"

            "🇬🇧 English\n"
            "Have you watched this anime?\n"
            "What do you think about it? 👀\n\n"

            "━━━━━━━━━━━━━━\n\n"

            "⚔️✨ Infinity Anime ✨⚔️\n"
            "📢 @InfinityAnimeIR"
        )

        send_photo(image_url, caption)

        send_poll(
            "🔥 نظرت چیه؟ / What do you think?",
            [
                "😍 عالیه! / Amazing!",
                "🔥 خوبه / Good!",
                "🙂 معمولیه / Average",
                "❌ دوست ندارم / Don't like it"
            ]
        )


# -----------------------------
# پست شب
# -----------------------------

def evening_post():

    lines = load_today()

    romaji = lines[1]
    english = lines[2] or romaji
    image_url = lines[3]
    topic_type = lines[4]
    question_fa = lines[5]
    question_en = lines[6]

    # سؤال‌هایی که جواب مشخص دارند
    if topic_type == "guess":

        caption = (
            "🎯🔥 جواب چالش صبح! 🔥🎯\n\n"

            "🇮🇷 فارسی\n"
            f"❓ {question_fa}\n\n"
            f"✅ جواب: {romaji}\n\n"
            f"🇬🇧 English\n"
            f"❓ {question_en}\n\n"
            f"✅ Answer: {english}\n\n"

            "😎 درست حدس زدی؟\n\n"

            "━━━━━━━━━━━━━━\n\n"

            "⚔️✨ Infinity Anime ✨⚔️\n"
            "📢 @InfinityAnimeIR"
        )

    # سؤال‌های نظری
    else:

        caption = (
            "💬🔥 نتیجه چالش امروز! 🔥💬\n\n"

            "🇮🇷 فارسی\n"
            f"❓ سؤال صبح: {question_fa}\n\n"
            "💭 این سؤال جواب درست یا غلط نداره!\n"
            "نظر خودت رو بگو و با بقیه مقایسه کن. 😎\n\n"

            "━━━━━━━━━━━━━━\n\n"

            "🇬🇧 English\n"
            f"❓ Morning question: {question_en}\n\n"
            "💭 There is no right or wrong answer!\n"
            "Share your opinion and compare it with others. 😎\n\n"

            "━━━━━━━━━━━━━━\n\n"

            "⚔️✨ Infinity Anime ✨⚔️\n"
            "📢 @InfinityAnimeIR"
        )

    send_photo(image_url, caption)


# -----------------------------
# اجرای پست
# -----------------------------

if POST_NUMBER == "morning":

    morning_post()

elif POST_NUMBER == "interactive":

    interactive_post()

elif POST_NUMBER == "evening":

    evening_post()

else:

    raise Exception(
        "POST_NUMBER نامعتبر است: " + POST_NUMBER
)
