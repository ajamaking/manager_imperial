import gspread, re
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
import logging

from utils.ui import COURSE_NAMES
# Настройка логгирования
logging.basicConfig(filename='app.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Авторизация Google Sheets API
scope = ['https://spreadsheets.google.com/feeds',
         'https://www.googleapis.com/auth/spreadsheets',
         'https://www.googleapis.com/auth/drive']
try:
    creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
    client = gspread.authorize(creds)
    logging.info("Google Sheets API подключение установлено.")
except Exception as e:
    logging.error(f"Ошибка при подключении к Google Sheets API: {e}")
    raise

# Открываем таблицу
try:
    sheet = client.open("courses").sheet1  # Убедись, что имя таблицы правильное
    logging.info("Таблица 'courses' открыта успешно.")
except Exception as e:
    logging.error(f"Ошибка при открытии таблицы 'courses': {e}")
    raise

# Изменяем название в удобочитаемом виде. Ну я не хотел изменять полтонны имена курсов и просто создал словарь :)

def remove_emoji(text):
    return re.sub(r'[^\w\s\-\/]', '', text).strip()

# Сохранение данные в гугл шит
def save_to_google_sheets(user_id, first_name, last_name, contact, course):
    try:
        now = datetime.now()
        date_str = now.strftime("%d-%m-%Y")
        time_str = now.strftime("%H:%M:%S")

        # Авто инкремент
        records = sheet.get_all_values()
        next_id = len(records)  # Первая строка - заголовки, так что просто считаем строки

        row_number = next_id  # это код нужен тупо для того чтобы сделать правильную нумерацию
        if row_number > 1:
            row_number -= 1

        # Получаем название курса более человеческом виде
        course_name = remove_emoji(COURSE_NAMES.get(course, "  Nomalum kurs"))

        # Формируем строку
        row = [next_id, user_id, first_name, last_name, contact, course_name, date_str, time_str]

        # Добавляем в таблицу
        sheet.append_row(row, value_input_option="USER_ENTERED")
        logging.info(f"Ariza foydalanuvchi {first_name} {last_name} (ID: {user_id}) uchun {course_name} kursiga qo'shildi.")

    except Exception as e:
        logging.error(f"{first_name} {last_name} (ID: {user_id}): {e} foydalanuvchi uchun ariza saqlashda xatolik yuz berdi.")

# Получить заявки
def get_all_applications():
    try:
        data = sheet.get_all_values()
        logging.info("Barcha arizalar muvaffaqiyatli qabul qilindi.")
        return data[1:]  # Пропускаем заголовок
    except Exception as e:
        logging.error(f"Arizalarni qabul qilishda xatolik yuz berdi: {e}")
        raise

# Функция нужен для рассылки
def get_all_user_ids():
    try:
        rows = sheet.get_all_values()[1:]  # пропускаем заголовок, опять же
        user_ids = []
        for row in rows:
            try:
                user_ids.append(int(row[1]))
            except ValueError:
                continue
        user_ids = list(set(user_ids))  # Возвращаем ID
        logging.info(f"{len(user_ids)} noyob user_id olindi.")
        return user_ids
    except Exception as e:
        logging.error(f"user_id ni olishda xatolik yuz berdi: {e}")
        raise


