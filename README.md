# 🎬 Video Downloader Telegram Bot

YouTube, Instagram va TikTok videolarini yuklaydigan Telegram bot.

---

## ⚙️ O'rnatish

### 1. Python o'rnatish
Python 3.10 yoki undan yuqori versiya kerak.

### 2. Kutubxonalarni o'rnatish
```bash
pip install -r requirements.txt
```

### 3. Bot tokenini olish
1. Telegramda [@BotFather](https://t.me/BotFather) ga yozing
2. `/newbot` buyrug'ini yuboring
3. Bot uchun nom va username bering
4. BotFather sizga token beradi (shunday ko'rinishda: `123456789:ABCDEFghijklm...`)

### 4. Tokenni sozlash
Bot tokenini `BOT_TOKEN` muhit o'zgaruvchisiga o'rnating yoki `bot.py` faylida `BOT_TOKEN` qiymatini tanishtiring.

Windows PowerShell uchun:
```powershell
$env:BOT_TOKEN = "123456789:ABCDEFghijklm..."
python bot.py
```

Linux/macOS uchun:
```bash
export BOT_TOKEN="123456789:ABCDEFghijklm..."
python bot.py
```

Agar muhit o'zgaruvchisi o'rnatilmagan bo'lsa, `bot.py` ham to'g'ridan-to'g'ri tokenni o'qiydi.

> `yt-dlp` ba'zi videolarni birlashtirish uchun `ffmpeg` ga muhtoj bo'lishi mumkin. Agar sizda `ffmpeg` o'rnatilmagan bo'lsa, bot endi uning o'rniga bitta MP4 oqimini yuklaydi.

### 5. Botni ishga tushirish
```bash
python bot.py
```

---

## 🚀 Foydalanish

Bot ishlayotganda Telegramga kiring va botga link yuboring:
- YouTube: `https://www.youtube.com/watch?v=dQw4w9WgXcQ`
- YouTube Shorts: `https://youtube.com/shorts/abc123`
- Instagram Reel: `https://www.instagram.com/reel/abc123/`
- TikTok: `https://www.tiktok.com/@user/video/123456`

---

## 🌟 Xususiyatlar
- ✅ YouTube videolari (yuqori sifat, 1080p gacha)
- ✅ YouTube Shorts
- ✅ Instagram Reels va postlar
- ✅ TikTok (watermark'siz)

---

## ⚠️ Muhim eslatmalar

- Telegram orqali maksimal **50 MB** fayl yuborish mumkin
- Xususiy yoki login talab qiladigan videolar yuklanmaydi
- `downloads/` papkasi avtomatik yaratiladi va fayllar yuklanib yuborilgandan so'ng o'chiriladi

---

## 🖥️ Server (VPS) da ishlatish (ixtiyoriy)

Agar bot 24/7 ishlashi kerak bo'lsa, Linux serverda `screen` yoki `systemd` orqali fon rejimida ishlatishingiz mumkin:

```bash
# screen bilan
screen -S videobot
python bot.py
# Ctrl+A, keyin D — fon rejimiga o'tish
```

---

## 📦 Fayllar tuzilishi
```
video_downloader_bot/
├── bot.py            # Asosiy bot kodi
├── requirements.txt  # Kerakli kutubxonalar
├── README.md         # Ushbu fayl
└── downloads/        # Vaqtinchalik yuklab olish papkasi (avtomatik yaratiladi)
```
