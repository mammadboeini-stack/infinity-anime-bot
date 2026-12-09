import os
import requests
from datetime import datetime

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHANNEL = "@InfinityAnimeIR"

posts = [
    """🎭🔥 GUESS THE ANIME!

🇮🇷 فارسی:
حدس بزن این انیمه چیه! 👀
جوابت رو در کامنت‌ها بنویس.
تقلب ممنوع! 😎

🇬🇧 English:
Can you guess the anime? 👀
Write your answer in the comments.
No cheating! 😎

⚔️ Infinity Anime ⚔️""",

    """🔥 ANIME OF THE DAY

🇮🇷 فارسی:
امروز وقت معرفی یک انیمه جذابه! 🌌

🇬🇧 English:
It's time for today's anime recommendation! 🌌

⚔️ Infinity Anime ⚔️"""
]

index = datetime.utcnow().timetuple().tm_yday % len(posts)
text = posts[index]

url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

response = requests.post(
    url,
    data={"chat_id": CHANNEL, "text": text},
    timeout=30
)

response.raise_for_status()
print("Post sent successfully!")
