""" Вывел основной меню на отдельный файл из-за того что она используется больше чем на одном месте """
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from utils.course_details import COURSE_ORDER

# Названия курсов для кнопок (с флагами и пробелами)
COURSE_NAMES = {
    "python": "🖥 Python", # python_course
    "kompyuter_savodxonligi": "💻 Kompyuter savodxonligi", # computer_literacy
    "dizayn_asoslari": "🎨 Grafik Dizayn", # design
    "ingliz_intensive": "⚡ INGLIZ Intensive",
    "ielts_multilevel": "🎓 IELTS / Multilevel",
    "rus_tili": "🇷🇺 Rus tili",
    "koreys_tili": "🇰🇷 Koreys tili",
    "turk_tili": "🇹🇷 Turk tili",
    "matematika": "➗ Matematika",
    "frontend": "🌐 FrontEnd",
    "smm": "📱 SMM / Mobilografiya",
    "mental_arifmetika": "🧮 Mental Arifmetika",
    "ingliz_tili": "🇬🇧 󠁧󠁢󠁥󠁮Ingliz tili",
    'general_english': "🇬🇧 General English"
}

def show_courses_ui(message, bot):
    markup = InlineKeyboardMarkup()
    for key in COURSE_ORDER:
        label = COURSE_NAMES.get(key, key.replace('_', ' ').title())  # Если нет флага, заменяем нижние подчеркивания на пробелы
        markup.add(InlineKeyboardButton(label, callback_data=key))

    bot.send_message(
        message.chat.id,
        "📚 <b>Mavjud kurslar:</b>\n\nQiziqqan kursingizni tanlang va batafsil maʼlumot oling!",
        reply_markup=markup,
        parse_mode="HTML"
    )
