from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton
from config import COURSE_IMAGES, COURSE_DETAILS
from .registration import start_registration
from utils.ui import show_courses_ui

def register_handlers(bot):
    @bot.message_handler(func=lambda message: message.text == "Kurslar")
    def show_courses(message):
        show_courses_ui(message, bot)

    @bot.callback_query_handler(func=lambda call: call.data in COURSE_IMAGES)
    def show_course_details(call: CallbackQuery):
        markup = InlineKeyboardMarkup()
        markup.add(
            InlineKeyboardButton("✅ Ro‘yxatdan o‘tish", callback_data=f"enroll|{call.data}"),
            InlineKeyboardButton("🔙 Kurslarga qaytish", callback_data="back_to_courses")
        )

        # Удаляем список курсов перед показом деталей, чтобы не мусорил чат
        bot.delete_message(call.message.chat.id, call.message.message_id)

        with open(COURSE_IMAGES[call.data], 'rb') as image:
            bot.send_photo(
                call.message.chat.id,
                image,
                caption=COURSE_DETAILS[call.data],
                parse_mode="HTML",
                reply_markup=markup
            )

    @bot.callback_query_handler(func=lambda call: call.data == "back_to_courses")
    def back_to_courses(call: CallbackQuery):
        bot.delete_message(call.message.chat.id, call.message.message_id)  # Удаляем описание курса
        show_courses(call.message)  # Возвращаем список курсов


    @bot.callback_query_handler(func=lambda call: call.data.startswith("enroll|"))
    def enroll_user(call: CallbackQuery):
        course_key = call.data.split("|")[1]
        bot.delete_message(call.message.chat.id, call.message.message_id)  # Удаляем подробности курса
        start_registration(bot, call.message.chat.id, course_key)  # Запускаем регистрацию

