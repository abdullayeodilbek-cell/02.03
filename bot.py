import re
import telebot
from telebot import types

TOKEN = "9213531128:AAG_GaWu0vbs_OmDn7TjErnno-oG0KPU_jw"
ADMIN_ID = 8778576611

bot = telebot.TeleBot(TOKEN)

user_data = {}

COUNTRY_INFO = {
    "🇪🇺 Shengen vizasi": "🇪🇺 <b>Shengen vizasi:</b>\nMuddati: 15–30 kun.\nHujjatlar: Pasport, bank ko'chirmasi, ish/o'qish joyidan ma'lumotnoma.",
    "🇺🇸 AQSh vizasi": "🇺🇸 <b>AQSh (B1/B2) vizasi:</b>\nDS-160 anketasi to'ldiriladi va elchixona suhbatiga tayyorgarlik ko'riladi.",
    "🇬🇧 Buyuk Britaniya": "🇬🇧 <b>Buyuk Britaniya vizasi:</b>\nKo'rib chiqish muddati: ~3 hafta.\nSafar maqsadi va moliyaviy hujjatlar aniq bo'lishi kerak.",
    "🇨🇦 Kanada vizasi": "🇨🇦 <b>Kanada vizasi:</b>\nOnlayn ariza topshiriladi, so'ng biometriya topshiriladi.",
    "🇩🇪 Germaniya vizasi": "🇩🇪 <b>Germaniya vizasi:</b>\nTuristik, mehmon, o'qish yoki ishchi yo'nalishlar bo'yicha hujjatlar tayyorlanadi."
}


def main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(
        types.KeyboardButton("🇪🇺 Shengen vizasi"),
        types.KeyboardButton("🇺🇸 AQSh vizasi")
    )
    markup.add(
        types.KeyboardButton("🇬🇧 Buyuk Britaniya"),
        types.KeyboardButton("🇨🇦 Kanada vizasi")
    )
    markup.add(
        types.KeyboardButton("🇩🇪 Germaniya vizasi")
    )
    return markup


def process_user_message(message):
    if not message.text:
        return

    chat_id = message.chat.id
    text = message.text.strip()

    if text == "/start":
        user_data[chat_id] = {"step": "choosing_country"}
        bot.send_message(
            chat_id,
            f"Assalomu alaykum, {message.from_user.first_name}! 🌍\n\n"
            "<b>AURELIA VISA</b> botiga xush kelibsiz.\n"
            "Avval qaysi davlat vizasi qiziqtirayotganini tanlang 👇",
            parse_mode="HTML",
            reply_markup=main_keyboard()
        )
        return

    if chat_id not in user_data:
        user_data[chat_id] = {"step": "choosing_country"}

    step = user_data[chat_id]["step"]

    # 1. Davlat tanlansa
    if text in COUNTRY_INFO:
        user_data[chat_id] = {
            "step": "waiting_fullname",
            "country": text
        }
        bot.send_message(
            chat_id,
            COUNTRY_INFO[text] + "\n\n"
            "Endi ariza qoldirish uchun <b>Ism va familiyangizni</b> yozib yuboring\n"
            "(masalan: <i>Azizbek Karimov</i>):",
            parse_mode="HTML"
        )
        return

    # 2. Ism-familiya kiritilsa
    if step == "waiting_fullname":
        user_data[chat_id]["fullname"] = text
        user_data[chat_id]["step"] = "waiting_phone"
        bot.send_message(
            chat_id,
            f"Rahmat, <b>{text}</b>!\n"
            "Endi siz bilan bog'lanish uchun <b>telefon raqamingizni</b> yozing\n"
            "(masalan: <i>+998 90 123 45 67</i>):",
            parse_mode="HTML"
        )
        return

    # 3. Telefon raqam kiritilsa
    if step == "waiting_phone":
        digits_only = re.sub(r"\D", "", text)
        if len(digits_only) < 7:
            bot.send_message(
                chat_id,
                "Iltimos, to'g'ri <b>telefon raqam</b> kiriting (masalan: <i>+998 90 123 45 67</i>):",
                parse_mode="HTML"
            )
            return

        country = user_data[chat_id].get("country", "Ko'rsatilmagan")
        fullname = user_data[chat_id].get("fullname", "Ko'rsatilmagan")
        username = f"@{message.from_user.username}" if message.from_user.username else "Mavjud emas"
        user_data[chat_id] = {"step": "choosing_country"}

        bot.send_message(
            chat_id,
            "✅ <b>Arizangiz qabul qilindi!</b>\n\n"
            f"🌍 Yo'nalish: <b>{country}</b>\n"
            f"👤 Ism-familiya: <b>{fullname}</b>\n"
            f"📞 Telefon: <b>{text}</b>\n\n"
            "Menejerimiz tez orada siz bilan bog'lanadi.\n"
            "Yana boshqa davlatni ko'rmoqchi bo'lsangiz, quyidan tanlang 👇",
            parse_mode="HTML",
            reply_markup=main_keyboard()
        )

        admin_text = (
            "🤖 <b>Yangi ariza — Telegram Bot (AURELIA VISA)</b>\n\n"
            f"🌍 <b>Yo'nalish:</b> {country}\n"
            f"👤 <b>Ism-familiya:</b> {fullname}\n"
            f"📞 <b>Telefon:</b> {text}\n"
            f"🔗 <b>Telegram:</b> {username}\n"
            f"🆔 <b>User ID:</b> <code>{chat_id}</code>"
        )
        bot.send_message(ADMIN_ID, admin_text, parse_mode="HTML")
        return

    bot.send_message(
        chat_id,
        "Iltimos, avval davlat tugmalaridan birini tanlang yoki <b>/start</b> bosing 👇",
        parse_mode="HTML",
        reply_markup=main_keyboard()
    )


@bot.message_handler(content_types=['text'])
def handle_message(message):
    process_user_message(message)


@bot.edited_message_handler(content_types=['text'])
def handle_edited_message(message):
    process_user_message(message)


print("Bot ishga tushdi...")
bot.infinity_polling(none_stop=True)