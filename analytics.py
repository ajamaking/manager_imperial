import matplotlib

#
matplotlib.use("Agg") # Использует headless-бэкенд

import matplotlib.pyplot as plt
from io import BytesIO
from .database import get_all_applications, remove_emoji
from .ui import COURSE_NAMES
from .course_details import COURSE_ORDER
# Словарь с курсами и их значениями
stats = {}
# Генерация статистику по заявкам
# Удаляем лишние символы (если нужно)
def get_clean_course_code(course_code: str) -> str:
    return course_code.strip().lower()

# Основная функция для генерации статистики
def generate_statistics():
    all_apps = get_all_applications()
    total_applications = len(all_apps)

    # Словарь кодов курсов с нулями
    global stats
    stats = {code: 0 for code in COURSE_NAMES.keys()}

    for row in all_apps:
        course_code = get_clean_course_code(row[5])  # row[5] — код курса, например 'python_course'

        course_code = course_code.replace(' ', '_')

        if course_code in stats:
            stats[course_code] += 1
        else:
            stats["unknown"] = stats.get("unknown", 0) + 1  # если что-то пошло не так

    # Генерируем финальный текст: заменяем коды на красивые названия с эмодзи
    pretty_stats = {
        COURSE_NAMES.get(code, "❓ Nomaʼlum kurs"): stats.get(code, 0)
        for code in COURSE_ORDER
        if code in COURSE_NAMES
    }

    return {
        "total_applications": total_applications,
        "course_statistics": pretty_stats
    }


# Эта функция генерирует изображение с графиком популярности курсов
def generate_statistics_image():
    generate_statistics()
    labels = [code for code in COURSE_ORDER if code in stats.keys()]
    values = [stats[label] for label in labels]

    max_value = max(values) if values else 1
    x_max = ((max_value // 10) + 1) * 10

    plt.figure(figsize=(10, 6))  # Увеличенный размер
    bars = plt.barh(labels, values, color="skyblue")


    for bar in bars:
        plt.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                 str(int(bar.get_width())), va='center')

    plt.xlabel("Arizalar soni")
    plt.ylabel("Kurslar")
    plt.title("Kurs boyicha arizalar soni")
    plt.xlim(0, max(x_max, 5))
    plt.tight_layout()

    image_stream = BytesIO()
    plt.savefig(image_stream, format='png')
    plt.close()
    image_stream.seek(0)
    return image_stream

