import logging

# Формат для логирования с эмодзи
log_format = "%(asctime)s - %(levelname)s - %(message)s"

# Настройка логирования
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Форматтер для логов
formatter = logging.Formatter(log_format, datefmt='%Y-%m-%d %H:%M:%S')

# Создаем обработчик для записи в файл
file_handler = logging.FileHandler('bot_errors.log', encoding='utf-8')
file_handler.setFormatter(formatter)

# Создаем обработчик для вывода в консоль
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)

# Обработчики к логгеру
logger.addHandler(file_handler)
logger.addHandler(console_handler)

# Ниже все функции для разных случаев логгирования
def log_error(message):
    try:
        logger.error(f"❌ {message}")
    except Exception as e:
        print(f"Ошибка логирования: {e}")


def log_info(message):
    try:
        logger.info(f"✅ {message}")
    except Exception as e:
        print(f"Ошибка логирования: {e}")


def log_warning(message):
    try:
        logger.warning(f"⚠️ {message}")
    except Exception as e:
        print(f"Ошибка логирования: {e}")


def log_debug(message):
    try:
        logger.debug(f"🔍 {message}")
    except Exception as e:
        print(f"Ошибка логирования: {e}")


def log_critical(message):
    try:
        logger.critical(f"🔥 {message}")
    except Exception as e:
        print(f"Ошибка логирования: {e}")
