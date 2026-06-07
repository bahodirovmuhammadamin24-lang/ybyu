import telebot
from google import genai
import io
from PIL import Image

# TOKENLAR (Bu yerga o'z ma'lumotlaringizni kiriting)
TELEGRAM_TOKEN = "8947740941:AAFwL0oFKF_WVS6QrEmMN3wkf63N0DHUlVg"
GEMINI_API_KEY = "AQ.Ab8RN6IQBpSj4rJZ4CH51iwtROgJCqVIfAvoo4m6sbXSHNFdbg"

# Clientlarni ishga tushirish
bot = telebot.TeleBot(TELEGRAM_TOKEN)
ai_client = genai.Client(api_key=GEMINI_API_KEY)

# Sun'iy intellekt uchun yo'riqnoma (Lotin alifbosida)
SYSTEM_INSTRUCTION = (
    "Siz — matematika va aniq fanlar bo'yicha hamma narsani biluvchi professorsiz. "
    "Sizning maqsadingiz — sizga yuborilgan har qanday matematik, fizik yoki mantiqiy masalalarni mutloqo TO'LIQ yechishdir. "
    "Har bir vazifa uchun siz quyidagilarni bajarishingiz kerak:\n"
    "1. Masala mohiyatini tushunish (matn, katta darajali tenglama, oliy matematika yoki geometriya bo'lsa ham).\n"
    "2. Mantiqiy tushuntirishlar bilan batafsil, bosqichma-bosqich (po-shagovo) yechimni taqdim etish.\n"
    "3. Yakuniy javobni aniq ko'rinadigan qilib ajratib ko'rsatish.\n"
    "Javoblar va tushuntirishlarni STROGO O'ZBEK TILIDA (lotin alifbosida) va tushunarli formatda yozing."
)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    text = (
        "🤖 **Men — Ultativ Matematik Sun'iy Intellekt botiman!**\n\n"
        "Men bu dunyodagi mutloqo **har qanday** masalani yecha olaman:\n"
        "• Oliy matematika, integrallar, matritsalar, differensial tenglamalar.\n"
        "• Fizika, kimyo va mantiqqa oid matnli masalalar.\n"
        "• Geometriya (hatto chizmalari bilan!).\n\n"
        "📥 **Shunchaki masala matnini yoki uning RASMINI menga yuboring!**"
    )
    bot.reply_to(message, text, parse_mode="Markdown")

# 1. MATNLI MASALALAR VA MISOLLAR
@bot.message_handler(func=lambda message: True)
def solve_text_math(message):
    user_query = message.text
    status_msg = bot.reply_to(message, "🤔 Yechim ustida o'ylayapman...")
    
    try:
        # Neyrotarmoqqa so'rov yuborish
        response = ai_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_query,
            config={'system_instruction': SYSTEM_INSTRUCTION}
        )
        
        # Javobni foydalanuvchiga yuborish
        bot.edit_message_text(response.text, chat_id=message.chat.id, message_id=status_msg.message_id)
        
    except Exception as e:
        bot.edit_message_text(f"❌ Hisoblashda xatolik yuz berdi: {e}", chat_id=message.chat.id, message_id=status_msg.message_id)

# 2. RASMLI MASALALARNI YECHISH
@bot.message_handler(content_types=['photo'])
def solve_photo_math(message):
    status_msg = bot.reply_to(message, "📸 Rasmni o'rganyapman va masalani yechyapman...")
    
    try:
        # Foydalanuvchidan rasmni yuklab olish
        file_info = bot.get_file(message.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        # Pillow orqali rasmni ochish
        image = Image.open(io.BytesIO(downloaded_file))
        
        # Rasm va yo'riqnomani neyrotarmoqqa yuborish
        response = ai_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[image, "Ushbu rasmdagi masalani yeching, bosqichlarini tushuntiring va aniq javobni bering."],
            config={'system_instruction': SYSTEM_INSTRUCTION}
        )
        
        bot.edit_message_text(response.text, chat_id=message.chat.id, message_id=status_msg.message_id)
        
    except Exception as e:
        bot.edit_message_text(f"❌ Rasmni tanib olishda yoki masalani yechishda xatolik yuz berdi. Xatolik: {e}", chat_id=message.chat.id, message_id=status_msg.message_id)

if __name__ == '__main__':
    print("Ultativ AI-bot ishga tushdi va hammasini yechishga tayyor...")
    bot.polling(none_stop=True)