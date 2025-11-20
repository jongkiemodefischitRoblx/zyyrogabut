import telebot
from telebot.types import Message

BOT_TOKEN = "8391492057:AAF9Y6ra1LCY2T2N45cQ-pqiDdxsKZq0hZM"
OWNER_ID = 8304443283  # ganti dengan ID Telegram kamu

bot = telebot.TeleBot(BOT_TOKEN)

# Simpan semua user yang pernah start
users = set()

@bot.message_handler(commands=['start'])
def start_cmd(message: Message):
    users.add(message.chat.id)
    bot.reply_to(message, "Bot aktif! 😎")

@bot.message_handler(commands=['shutdown'])
def shutdown_cmd(message: Message):
    if message.from_user.id != OWNER_ID:
        return bot.reply_to(message, "❌ Kamu bukan owner.")

    parts = message.text.split(" ", 1)
    if len(parts) < 2:
        return bot.reply_to(message, "Contoh: /shutdown Bot akan dimatikan")

    shutdown_text = parts[1]

    # Kirim pesan ke semua user
    for uid in users:
        try:
            bot.send_message(uid, f"⚠ BOT SHUTDOWN ⚠\n\n{shutdown_text}")
        except:
            pass

    bot.reply_to(message, "Bot berhasil shutdown. Bye!")

    # Stop polling
    bot.stop_polling()

# Mulai bot
print("SimpleBotz Running...")
bot.infinity_polling(skip_pending=True)
