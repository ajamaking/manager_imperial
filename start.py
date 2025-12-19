from telebot.types import ReplyKeyboardMarkup, KeyboardButton
from .admin import show_admin_menu, is_admin

def register_handlers(bot):
    @bot.message_handler(commands=['start'])
    def start(message):
        show_main_menu(bot, message)

    @bot.message_handler(func=lambda message: message.text == "Admin panel")
    def handle_admin_button(message):
        show_admin_menu(bot, message)

def show_main_menu(bot, message):
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton("Kurslar"))
    markup.add(KeyboardButton("☎ Ishonch telefoni"))

    # Если пользователь — админ, добавляем кнопку админа
    if is_admin(message.from_user.id):
        markup.add(KeyboardButton("Admin panel"))

    bot.send_message(
        message.chat.id,
        "Salom! 👋 <b>O‘quv markazimizga</b> xush kelibsiz! 🎓\n\n"
        "Quyidagi tugmani bosib, mavjud kurslar bilan tanishing.",
        reply_markup=markup,
        parse_mode="HTML"
    )
