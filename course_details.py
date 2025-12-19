import os

COURSE_DIR = os.path.join(os.path.dirname(__file__), '../courses')
COURSE_ORDER = [
    "ingliz_tili",
    "general_english",
    "ielts_multilevel",
    "ingliz_intensive",
    "rus_tili",
    "turk_tili",
    "koreys_tili",
    'matematika',
    "mental_arifmetika",
    "python",
    "kompyuter_savodxonligi",
    "dizayn_asoslari",
    "smm",
    "frontend"
]

def load_course_details():
    course_details = {}
    for filename in os.listdir(COURSE_DIR):
        if filename.endswith('.txt'):
            key = filename.replace('.txt', '')
            with open(os.path.join(COURSE_DIR, filename), 'r', encoding='utf-8') as f:
                course_details[key] = f.read()
    return course_details

COURSE_DETAILS = load_course_details()
