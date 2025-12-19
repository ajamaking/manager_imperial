from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

from utils.database import get_all_applications
from utils.analytics import generate_statistics, generate_statistics_image
from utils.database import get_all_user_ids
from utils.logger import log_info, log_error
from config import ADMIN_ID

applications_per_page = 5
broadcast_states = {}

admin_pages = {}  # Сохраняет текущую страницу для каждого админа. Коротко хранений сессий

def is_admin(user_id):
    return user_id == ADMIN_ID

def is_admin_message(msg):
    return msg.from_user.id == ADMIN_ID and msg.text in ["Admin panel", "📋 Arizalar", "📊 Statistika", "🔙 Orqaga"]

def show_admin_menu(bot, message):
    if not is_admin(message.from_user.id):
        return

    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton("📋 Arizalar"), KeyboardButton("📊 Statistika"),
               KeyboardButton("📢 Jo'natish"), KeyboardButton("🔙 Orqaga"))

    bot.send_message(message.chat.id, "Admin panelga xush kelibsiz!", reply_markup=markup)

def handle_admin_command(bot, message):
    if not is_admin(message.from_user.id):
        return

    if message.text == "📋 Arizalar":
        admin_pages[message.chat.id] = 0
        send_applications_page(bot, message.chat.id, 0)

    elif message.text == "📊 Statistika":
        stats = generate_statistics()

        stats_text = "📊 <b>Arizalar statistikasi:</b>\n\n"
        stats_text += f"Umumiy arizalar soni: <b>{stats['total_applications']}</b>\n\n"
        stats_text += "<b>Kurslar bo‘yicha arizalar soni:</b>\n"

        for course, count in stats['course_statistics'].items():
            stats_text += f"{course}: <b>{count}</b> ta ariza\n"

        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("📸 Jadval yuborilsinmi?", callback_data="send_chart"))

        bot.send_message(message.chat.id, stats_text, parse_mode="HTML", reply_markup=markup)


    elif message.text == "📢 Jo'natish":
        markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        markup.add(
            KeyboardButton("📨 Barcha foydalanuvchilarga"),
            KeyboardButton("🎯 ID orqali"),
            KeyboardButton("📚 Kurs bo‘yicha"),
            KeyboardButton("🔙 Orqaga")
        )

        bot.send_message(message.chat.id, "Kimga xabar yubormoqchisiz?", reply_markup=markup)

    elif message.text == "🔙 Orqaga":
        from .start import show_main_menu  # Импортируем здесь, чтобы избежать циклического импорта
        show_main_menu(bot, message)


# Рассылка
def handle_broadcast_command(bot, message):
    chat_id = message.chat.id
    if not is_admin(chat_id):
        return

    if message.text == "📨 Barcha foydalanuvchilarga":
        broadcast_states[chat_id] = {"target": "all"}
        msg = bot.reply_to(message, "Habarning matnning kiriting")
        bot.register_next_step_handler(msg, lambda msg: process_broadcast_message(bot, msg))

    elif message.text == "🎯 ID orqali":
        msg = bot.reply_to(message, "Foydalanuvchining ID kiriting")
        bot.register_next_step_handler(msg, lambda msg: ask_broadcast_text(bot, msg, target="user"))

    elif message.text == "📚 Kurs bo‘yicha":
        msg = bot.reply_to(message, "Kursning nomini kiriting")
        bot.register_next_step_handler(msg, lambda msg: ask_broadcast_text(bot, msg, target="course"))


def ask_broadcast_text(bot, message, target):
    chat_id = message.chat.id
    broadcast_states[chat_id] = {"target": target}

    if target == "user":
        broadcast_states[chat_id]["user_id"] = int(message.text)
    elif target == "course":
        broadcast_states[chat_id]["course"] = message.text.strip()

    msg = bot.reply_to(message, "Habarning matnning kiriting")
    bot.register_next_step_handler(msg, lambda msg: process_broadcast_message(bot, msg))

def process_broadcast_message(bot, message):
    chat_id = message.chat.id
    state = broadcast_states.get(chat_id)

    if not state or not message.text:
        bot.send_message(chat_id, "Nimadir xatolik berdi. Qaytan bir urunib koring")
        return

    text = message.text
    target = state.get("target")

    if target == "all":
        user_ids = get_all_user_ids()
    elif target == "user":
        user_ids = [state.get("user_id")]
    elif target == "course":
        user_ids = get_user_ids_by_course(state.get("course"))
    else:
        user_ids = []

    sent = 0
    for user_id in user_ids:
        try:
            bot.send_message(user_id, text)
            sent += 1
        except Exception as e:
            log_error(f"Foydalanuvchiga yuborishda xatolik yuz berdi {user_id}: {e}")

    bot.send_message(chat_id, f"Xabar {sent} foydalanuvchiga yuborildi.")
    broadcast_states.pop(chat_id, None)

def get_user_ids_by_course(course_name):
    from utils.database import get_all_applications
    records = get_all_applications()
    return [r[1] for r in records if r[5].lower() == course_name.lower()]  # r[1] — user_id, r[5] — курс

# Заявки в виде пагинаций
def send_applications_page(bot, chat_id, page):
    all_apps = get_all_applications()
    total = len(all_apps)

    start = page * applications_per_page
    end = start + applications_per_page
    items = all_apps[start:end]

    if not items:
        bot.send_message(chat_id, "Arizalar mavjud emas")
        return

    text = "📋 <b>Arizalar:</b>\n\n"
    text += "<b>№</b> | <b>FIO</b>                | <b>TELEFON</b>    | <b>COURSE</b>\n"
    text += "-----------------------------------------------\n"
    for i, row in enumerate(items, start=1 + start):
        # Используем символы для улучшения выравнивания
        text += f"<b>{i}.</b> {row[2]:<20} | {row[4]:<18} | <i>{row[5]}</i>\n"

    markup = InlineKeyboardMarkup()
    buttons = []
    if start > 0:
        buttons.append(InlineKeyboardButton("⬅️ Orqaga", callback_data="prev_page"))
    if end < total:
        buttons.append(InlineKeyboardButton("➡️ Oldinga", callback_data="next_page"))
    if buttons:
        markup.row(*buttons)

    bot.send_message(chat_id, text, parse_mode="HTML", reply_markup=markup)
    admin_pages[chat_id] = page

def handle_admin_callbacks(bot, call):
    if not is_admin(call.from_user.id):
        return

    if call.data == "prev_page":
        page = admin_pages.get(call.message.chat.id, 0)
        page = max(page - 1, 0)
        admin_pages[call.message.chat.id] = page

        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass

        send_applications_page(bot, call.message.chat.id, page)

    elif call.data == "next_page":
        page = admin_pages.get(call.message.chat.id, 0)
        admin_pages[call.message.chat.id] = page + 1

        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass

        send_applications_page(bot, call.message.chat.id, page + 1)

    if call.data == "send_statistics":

        statistics = generate_statistics()

        # Формируем сводку по заявкам
        statistics_text = "📊 <b>Arizalar boyicha statistika</b>\n\n"

        statistics_text += f"Umumiy arizalar soni: {statistics['total_applications']}\n\n"

        statistics_text += "<b>Kurslar bo'yicha arizalar soni:</b>\n"
        print(statistics_text)
        for course, count in statistics["course_statistics"].items():
            statistics_text += f"{course}: {count} arizalar\n"

        bot.send_message(call.message.chat.id, statistics_text, parse_mode="HTML")

        markup = ReplyKeyboardMarkup(resize_keyboard=True)

        markup.add(KeyboardButton("📈 Grafikni yuborish"))

        bot.send_message(call.message.chat.id, "Ushbu statistika bilan grafikni ham yuborishingiz mumkin.",
                         reply_markup=markup)


    elif call.data == "send_chart":

        # Генерация изображения с графиком
        image = generate_statistics_image()
        bot.send_photo(call.message.chat.id, photo=image)

        markup = ReplyKeyboardMarkup(resize_keyboard=True)

        markup.add(KeyboardButton("🔙 Orqaga"))

        bot.send_message(call.message.chat.id, "Grafik yuborildi", reply_markup=markup)