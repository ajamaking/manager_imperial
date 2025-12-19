from telebot.types import Message

def register_hotline_handler(bot):
    @bot.message_handler(func=lambda m: m.text == "☎ Ishonch telefoni")
    def send_hotline_info(message: Message):
        hotline_text = (
            "☎ Ishonch telefoni:\n\n"
                "📞 <b>Umumiy savollar uchun:</b> +998 (90) 123-45-67\n"
                "💬 <b>Texnik yordam:</b> +998 (90) 765-43-21\n"
                "🕒 <b>Ish vaqti:</b> Dushanba–Shanba, 9:00 dan 21:00 gacha"
        )
        bot.send_message(message.chat.id, hotline_text, parse_mode="HTML")
