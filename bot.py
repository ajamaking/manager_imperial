import telebot
from config import TOKEN, ADMIN_ID
from handlers import start, courses, hotline
from handlers.admin import handle_admin_command, handle_admin_callbacks, is_admin_message
from utils.logger import log_info, log_error

bot = telebot.TeleBot(TOKEN)

# Регистрируем хендлеры
start.register_handlers(bot)
courses.register_handlers(bot)
hotline.register_hotline_handler(bot)

@bot.message_handler(func=is_admin_message)
def admin_entry(message):
    handle_admin_command(bot, message)

@bot.callback_query_handler(func=lambda call: True)
def admin_callback(call):
    handle_admin_callbacks(bot, call)

@bot.message_handler(func=lambda message: message.from_user.id == ADMIN_ID and
                                          message.text in
                                          ["📢 Jo'natish", "🔙 Orqaga", "📨 Barcha foydalanuvchilarga",
                                           "🎯 ID orqali", "📚 Kurs bo'yicha", "🗑 Arizani o'chirish"])

def admin_keyboard_handler(message):
    from handlers.admin import handle_admin_command, handle_broadcast_command
    if message.text == "📢 Jo'natish" or message.text == "🔙 Orqaga":
        handle_admin_command(bot, message)
    else:
        handle_broadcast_command(bot, message)

try:
    log_info("🚀 Bot ishga tushdi va xabarlarni kutmoqda")
    bot.infinity_polling(skip_pending=True,
                         timeout=10,
                         long_polling_timeout=30)
except Exception as e:
    log_error(f"❌ Botni ishga tushirishda xatolik: {e}")




