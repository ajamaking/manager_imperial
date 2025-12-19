import re

from telebot.types import ReplyKeyboardMarkup, KeyboardButton
from utils.database import save_to_google_sheets
from utils.ui import show_courses_ui, COURSE_NAMES
from config import ADMIN_ID
user_data = {}  # Временное хранилище данных пользователей

# Шаги или состояние регистрации
STAGE_NAME = 'name'
STAGE_LAST_NAME = 'last_name'
STAGE_CONTACT = 'contact'


# Словарь с курсами для отображения в более удобочитаемом виде


# Функция для начала регистрации
def start_registration(bot, chat_id, course):
    user_data[chat_id] = {"course": course, "stage": STAGE_NAME}

    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton("🔙 Orqaga"))

    bot.send_message(chat_id, "Ismingizni kiriting:", reply_markup=markup)
    bot.register_next_step_handler_by_chat_id(chat_id, get_first_name, bot)

# Получаем имя пользователя
def get_first_name(message, bot):
    if message.text == "🔙 Orqaga":
        show_courses_ui(message, bot)
        return

    if not re.fullmatch(r"[A-Za-zА-Яа-яЁё\-\' ]{2,30}", message.text.strip()):
        bot.send_message(message.chat.id, "❗ Iltimos, to'g'ri nom kiriting (faqat harflar).")
        bot.register_next_step_handler_by_chat_id(message.chat.id, get_first_name, bot)
        return

    user_data[message.chat.id]["first_name"] = message.text.strip()
    user_data[message.chat.id]["stage"] = STAGE_LAST_NAME
    bot.send_message(message.chat.id, "Familiyangizni kiriting:")
    bot.register_next_step_handler_by_chat_id(message.chat.id, get_last_name, bot)


# Получаем фамилию пользователя
def get_last_name(message, bot):
    if message.text == "🔙 Orqaga":
        user_data[message.chat.id]["stage"] = STAGE_NAME
        bot.send_message(message.chat.id, "Ismingizni kiriting:")
        bot.register_next_step_handler_by_chat_id(message.chat.id, get_first_name, bot)
        return

    if not re.fullmatch(r"[A-Za-zА-Яа-яЁё\-\' ]{2,30}", message.text.strip()):
        bot.send_message(message.chat.id, "❗ Iltimos, to'g'ri familiyani kiriting (faqat harflar).")
        bot.register_next_step_handler_by_chat_id(message.chat.id, get_last_name, bot)
        return
    markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    contact_button = KeyboardButton("📞 Kontaktni ulashish", request_contact=True)
    markup.add(contact_button)
    markup.add(KeyboardButton("🔙 Orqaga"))


    user_data[message.chat.id]["last_name"] = message.text.strip()
    user_data[message.chat.id]["stage"] = STAGE_CONTACT
    bot.send_message(message.chat.id,
                     "📱 Iltimos, telefon raqamingizni yuboring yoki tugmadan foydalaning:",
                     reply_markup=markup)
    bot.register_next_step_handler_by_chat_id(message.chat.id, get_contact, bot)


# Получаем контакт и записываем на гугл шит
def get_contact(message, bot):
    if message.text == "🔙 Orqaga":
        user_data[message.chat.id]["stage"] = STAGE_LAST_NAME
        bot.send_message(message.chat.id, "Familiyangizni kiriting:")
        bot.register_next_step_handler_by_chat_id(message.chat.id, get_last_name, bot)
        return

    contact = None

    if message.contact and message.contact.phone_number:
        contact = message.contact.phone_number
    elif message.text.strip():
        contact = message.text.strip()
    contact_clean = contact.replace(" ", "")
    if not re.fullmatch(r"\+?\d{7,12}", contact_clean):
        bot.send_message(message.chat.id, "❗ Iltimos, to‘g‘ri telefon raqamini yuboring (faqat raqamlar, + ixtiyoriy).")
        bot.register_next_step_handler_by_chat_id(message.chat.id, get_contact, bot)
        return

    user_data[message.chat.id]["contact"] = contact


    # Кнопки подтверждения
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton("Ha"))
    markup.add(KeyboardButton("Yo'q"))
    markup.add(KeyboardButton("🔙 Orqaga"))

    confirmation_text = (
        f"📋 <b>Maʼlumotlaringizni tasdiqlang:</b>\n\n"
        f"👤 <b>Ism:</b> {user_data[message.chat.id]['first_name']}\n"
        f"👥 <b>Familiya:</b> {user_data[message.chat.id]['last_name']}\n"
        f"📞 <b>Kontakt:</b> {user_data[message.chat.id]['contact']}\n"
        f"📚 <b>Kurs:</b> {COURSE_NAMES.get(user_data[message.chat.id]['course'], 'Nomaʼlum kurs')}"
    )

    bot.send_message(message.chat.id, confirmation_text, reply_markup=markup, parse_mode="HTML")
    bot.register_next_step_handler_by_chat_id(message.chat.id, confirm_registration, bot)


# Подтверждение регистрации
def confirm_registration(message, bot):
    chat_id = message.chat.id

    if message.text == "Ha":
        user_info = user_data.get(chat_id, {})
        save_to_google_sheets(
            user_id=chat_id,
            first_name=user_info["first_name"],
            last_name=user_info["last_name"],
            contact=user_info["contact"],
            course=user_info["course"]
        )

        markup = ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(KeyboardButton("Kurslar"))

        bot.send_message(
            chat_id,
            "✅ Siz kursga muvaffaqiyatli yozildingiz! Tez orada siz bilan bog'lanamiz.\n\n🔹 "
            "Kurslar ro'yxatiga qaytish uchun quyidagi tugmani bosing.",
            reply_markup=markup
        )
        bot.send_message(
            ADMIN_ID,
            f'''✅ Foydalanuvchi {user_info["first_name"]} {user_info["last_name"]} (ID: {chat_id}) {COURSE_NAMES[user_info["course"]]} kursiga qo'shildi.''',
            reply_markup=markup
        )
        del user_data[chat_id]

    elif message.text == "Yo'q":
        # Если пользователь отменил регистрацию, возвращаем список курсов.
        bot.send_message(chat_id, "❌ Roʻyxatdan oʻtish bekor qilindi.")
        show_courses_ui(message, bot)

    elif message.text == "🔙 Orqaga":
        stage = user_data[chat_id]["stage"]
        if stage == STAGE_NAME:
            bot.send_message(chat_id, "Ismingizni kiriting:")
            bot.register_next_step_handler_by_chat_id(chat_id, get_first_name, bot)
        elif stage == STAGE_LAST_NAME:
            bot.send_message(chat_id, "Familiyangizni kiriting:")
            bot.register_next_step_handler_by_chat_id(chat_id, get_last_name, bot)
        elif stage == STAGE_CONTACT:
            markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
            contact_button = KeyboardButton("📞 Kontaktni ulashish", request_contact=True)
            markup.add(contact_button)
            markup.add(KeyboardButton("🔙 Orqaga"))
            bot.send_message(message.chat.id,
                            "📱 Iltimos, telefon raqamingizni yuboring yoki tugmadan foydalaning:",
                            reply_markup=markup)

            bot.register_next_step_handler_by_chat_id(chat_id, get_contact, bot)

    else:
        bot.send_message(chat_id, "❗ Iltimos faqat Ha, Yo'q yoki Orqaga tugmalardan foydalaning")
        bot.register_next_step_handler_by_chat_id(chat_id, confirm_registration, bot)
