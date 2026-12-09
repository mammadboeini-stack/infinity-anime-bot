import requests
from telegram import Bot

# =========================
# Telegram Bot
# =========================

TOKEN = 9295825735:AAFen80X2bC5we6Wahgr9PPYKUGyAsRQIzg
CHAT_ID = "@InfinityAnimeIR"

bot = Bot(token=TOKEN)


# =========================
# پیدا کردن عکس انیمه
# =========================

def find_anime_image(anime_name):

    url = "https://api.jikan.moe/v4/anime"

    params = {
        "q": anime_name,
        "limit": 1
    }

    response = requests.get(url, params=params)

    if response.status_code != 200:
        return None

    data = response.json()

    if not data.get("data"):
        return None

    anime = data["data"][0]

    image = (
        anime
        .get("images", {})
        .get("jpg", {})
        .get("large_image_url")
    )

    return image


# =========================
# ارسال عکس + متن
# =========================

def send_anime_post(anime_name, text):

    image_url = find_anime_image(anime_name)

    if image_url:

        bot.send_photo(
            chat_id=CHAT_ID,
            photo=image_url,
            caption=text
        )

        print("✅ عکس و متن ارسال شد.")

    else:

        bot.send_message(
            chat_id=CHAT_ID,
            text=text
        )

        print("⚠️ عکس پیدا نشد؛ فقط متن ارسال شد.")


# =========================
# تست بات
# =========================

send_anime_post(
    "One Piece",
    """🔥 معرفی انیمه One Piece

🏴‍☠️ یکی از محبوب‌ترین انیمه‌های ماجراجویی و فانتزی.

⭐ مناسب برای طرفداران داستان‌های طولانی و هیجان‌انگیز.

🎌 Infinity Anime"""
)
