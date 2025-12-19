import os

# Папка, где будут храниться описания курсов
COURSES_DIR = "courses"

# Курсы и примерный шаблон описания (можно подставить свои)
courses = {
    "python_course": "🐍 Python uchun boshlang‘ich kurs",
    "computer_literacy": "💻 Kompyuter savodxonligi",
    "design": "🎨 Dizayn asoslari",
    "ielts_multilevel": "🇬🇧 IELTS / Multilevel",
    "ingliz_intensive": "🇬🇧 INGLIZ TILI Intensive",
    "rus_tili": "🇷🇺 Rus tili",
    "koreys_tili": "🇰🇷 Koreys tili",
    "turk_tili": "🇹🇷 Turk tili",
    "matematika": "➗ Matematika",
    "frontend": "🌐 Front End",
    "backend": "💻 Back End",
    "smm": "📱 SMM - ijtimoiy tarmoqlar bilan ishlash",
}

# Шаблон, который вставится в каждый файл
template = """<b>{title}</b>

Bu kurs bo‘yicha tafsilotlar tez orada yangilanadi.

📅 Boshlanish sanasi:  
⏳ Davomiyligi:  
💰 Narxi:  
"""

# Создаём папку, если не существует
os.makedirs(COURSES_DIR, exist_ok=True)

# Создаём файлы и записываем содержимое
for key, title in courses.items():
    path = os.path.join(COURSES_DIR, f"{key}.txt")
    with open(path, "w", encoding="utf-8") as file:
        file.write(template.format(title=title))

print("✅ Kurs fayllari yaratildi va to‘ldirildi!")
