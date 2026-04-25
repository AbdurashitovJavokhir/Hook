import os
import re
import asyncio
import logging
import shutil
from pathlib import Path
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, filters, ContextTypes
import yt_dlp

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
if not BOT_TOKEN or BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
    logger.error("BOT_TOKEN is not configured. Set the BOT_TOKEN environment variable or update bot.py.")
    raise SystemExit("BOT_TOKEN is not configured. Set BOT_TOKEN in the environment or bot.py.")

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)

FFMPEG_AVAILABLE = shutil.which("ffmpeg") is not None
if not FFMPEG_AVAILABLE:
    logger.warning("ffmpeg is not installed or not on PATH. Bot will download single-stream formats when merging is not possible.")

URL_PATTERNS = {
    "youtube": r"(https?://)?(www\.)?(youtube\.com/watch\?v=|youtu\.be/|youtube\.com/shorts/)[\w\-]+",
    "instagram": r"(https?://)?(www\.)?instagram\.com/(p|reel|tv)/[\w\-]+",
    "tiktok": r"(https?://)?(www\.|vm\.)?tiktok\.com/[\w\-@/]+",
}

def detect_platform(url: str) -> str | None:
    for platform, pattern in URL_PATTERNS.items():
        if re.search(pattern, url, re.IGNORECASE):
            return platform
    return None

def get_ydl_opts(platform: str, output_path: str) -> dict:
    base_opts = {
        "outtmpl": output_path,
        "quiet": True,
        "no_warnings": True,
    }
    if FFMPEG_AVAILABLE:
        base_opts["merge_output_format"] = "mp4"

    if platform == "tiktok":
        format_str = "best[ext=mp4]/best" if not FFMPEG_AVAILABLE else "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
        return {
            **base_opts,
            "format": format_str,
            "extractor_args": {
                "tiktok": {
                    "webpage_download": True,
                    "api_hostname": "api22-normal-c-useast2a.tiktokv.com",
                }
            },
        }
    elif platform == "instagram":
        return {
            **base_opts,
            "format": "best[ext=mp4]/best" if not FFMPEG_AVAILABLE else "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        }
    else:
        return {
            **base_opts,
            "format": "best[ext=mp4]/best" if not FFMPEG_AVAILABLE else "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        }

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "👋 Salom! Men video yuklovchi botman.\n\n"
        "📎 Quyidagi platformalardan link yuboring:\n"
        "• 🎬 YouTube (video & Shorts)\n"
        "• 📸 Instagram (Reels & Posts)\n"
        "• 🎵 TikTok (watermark'siz)\n\n"
        "⚡ Men videoni yuqori sifatda yuklab beraman!"
    )
    await update.message.reply_text(text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "ℹ️ *Yordam*\n\n"
        "Faqat video linkini yuboring, men qolganini qilaman.\n\n"
        "*Qo'llab-quvvatlanadigan platformalar:*\n"
        "✅ YouTube\n"
        "✅ YouTube Shorts\n"
        "✅ Instagram Reels\n"
        "✅ TikTok (watermark'siz)\n\n"
        "*Eslatma:* Ayrim xususiy yoki yosh cheklovi bo'lgan videolar yuklanmasligi mumkin."
    )
    await update.message.reply_text(text, parse_mode="Markdown")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    text = message.text.strip()

    # URL topish
    url_regex = r"https?://[^\s]+"
    urls = re.findall(url_regex, text)

    if not urls:
        await message.reply_text(
            "❌ Link topilmadi. Iltimos, to'g'ri URL yuboring.\n"
            "Masalan: https://www.tiktok.com/@user/video/123456"
        )
        return

    url = urls[0]
    platform = detect_platform(url)

    if not platform:
        await message.reply_text(
            "⚠️ Faqat YouTube, Instagram va TikTok linklarini qabul qilaman."
        )
        return

    platform_names = {
        "youtube": "YouTube",
        "instagram": "Instagram",
        "tiktok": "TikTok",
    }

    status_msg = await message.reply_text(
        f"⏳ {platform_names[platform]} videoси yuklanmoqda... Biroz kuting."
    )

    output_template = str(DOWNLOAD_DIR / f"%(id)s.%(ext)s")
    ydl_opts = get_ydl_opts(platform, output_template)

    try:
        loop = asyncio.get_event_loop()

        def download():
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                return info

        info = await loop.run_in_executor(None, download)

        # Yuklab olingan faylni topish
        video_id = info.get("id", "")
        video_files = list(DOWNLOAD_DIR.glob(f"{video_id}.*"))

        if not video_files:
            # Boshqa usulda qidirish
            video_files = list(DOWNLOAD_DIR.glob("*.mp4"))
            if not video_files:
                video_files = list(DOWNLOAD_DIR.glob("*.mkv"))

        if not video_files:
            await status_msg.edit_text("❌ Video fayl topilmadi. Qayta urinib ko'ring.")
            return

        video_path = video_files[0]
        file_size_mb = video_path.stat().st_size / (1024 * 1024)

        if file_size_mb > 50:
            await status_msg.edit_text(
                f"⚠️ Video hajmi juda katta ({file_size_mb:.1f} MB).\n"
                "Telegram 50 MB gacha fayllarni qabul qiladi."
            )
            video_path.unlink(missing_ok=True)
            return

        await status_msg.edit_text("📤 Video yuborilmoqda...")

        title = info.get("title", "Video")
        caption = f"📹 {title[:200]}"

        with open(video_path, "rb") as video_file:
            await message.reply_video(
                video=video_file,
                caption=caption,
                supports_streaming=True,
                read_timeout=120,
                write_timeout=120,
            )

        await status_msg.delete()

        # Faylni o'chirish
        video_path.unlink(missing_ok=True)

    except yt_dlp.utils.DownloadError as e:
        error_msg = str(e).lower()
        if "private" in error_msg or "login" in error_msg:
            msg = "🔒 Bu video xususiy yoki kirish uchun login talab qiladi."
        elif "age" in error_msg:
            msg = "🔞 Bu videoda yosh cheklovi bor."
        elif "not available" in error_msg:
            msg = "❌ Video mavjud emas yoki o'chirilgan."
        else:
            msg = f"❌ Yuklab bo'lmadi: {str(e)[:200]}"
        await status_msg.edit_text(msg)
        logger.error(f"DownloadError: {e}")

    except Exception as e:
        await status_msg.edit_text("❌ Xatolik yuz berdi. Qayta urinib ko'ring.")
        logger.error(f"Unexpected error: {e}")

        # Eski fayllarni tozalash
        for f in DOWNLOAD_DIR.glob("*"):
            try:
                f.unlink()
            except Exception:
                pass

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot ishga tushdi...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
