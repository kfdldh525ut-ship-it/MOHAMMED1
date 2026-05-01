import logging
import asyncio
import edge_tts
import os
import nest_asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.request import HTTPXRequest

# حل مشكلة تعارض الـ Event Loop
nest_asyncio.apply()

# إعداد السجلات
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# --- الإعدادات ---
TOKEN = '8124166840:AAFkR-A3SGipCKcQDZuqjtbqrkd9gYahb_4'
VOICE = "ar-EG-SalmaNeural"


# دالة تحويل النص لصوت
async def generate_tts(text, output_file):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(output_file)


# أمر البداية
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً بك! أرسل لي أي نص وسأحوله لك إلى مقطع صوتي بجودة عالية.(المبرمج:محمد اثير)")


# معالجة الرسائل
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    chat_id = update.message.chat_id
    voice_file = f"voice_{chat_id}.mp3"

    status_msg = await update.message.reply_text("جاري تحويل النص إلى صوت... 🎤")

    try:
        await generate_tts(user_text, voice_file)
        with open(voice_file, 'rb') as audio:
            await update.message.reply_audio(audio=audio, title="الملف الصوتي")
        await status_msg.delete()
    except Exception as e:
        await update.message.reply_text(f"حدث خطأ: {e}")
    finally:
        if os.path.exists(voice_file):
            os.remove(voice_file)


if __name__ == '__main__':
    # إعداد طلب الاتصال بمهلة زمنية طويلة لتجنب الـ TimedOut
    built_request = HTTPXRequest(connect_timeout=30, read_timeout=30)

    application = (
        Application.builder()
        .token(TOKEN)
        .request(built_request)
        .build()
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("البوت بدأ العمل...")
    # استخدام drop_pending_updates لتجنب الازدحام عند التشغيل
    application.run_polling(timeout=30, drop_pending_updates=True)