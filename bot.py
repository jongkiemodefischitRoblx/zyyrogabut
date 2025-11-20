import telebot
import json
import threading
import time
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ===========================
# KONFIGURASI
# ===========================
MAIN_TOKEN = "8391492057:AAF9Y6ra1LCY2T2N45cQ-pqiDdxsKZq0hZM"  # Bot developer
DEVELOPER_ID = 8304443283        # ID Owner/Developer
DATA_FILE = "data.json"

main_bot = telebot.TeleBot(MAIN_TOKEN)


# ===========================
# SYSTEM LOAD / SAVE
# ===========================
def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {
            "bots": {},      # token bot → { aktif: True }
            "welcome": "Hello Welcome To SimpleBotzZyyro\n\nKirim Pesan Anda Untuk Di Kirim Ke Owner Bot👾",
            "blocked": [],   # user id diblokir dari seluruh bot
        }

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=3)


data = load_data()


# ==========================================================
#                 FUNGSI KHUSUS CHILD BOT
# ==========================================================
def run_child_bot(bot_token):

    bot = telebot.TeleBot(bot_token)

    @bot.message_handler(content_types=["text", "photo"])
    def forward_to_owner(msg):
        user_id = msg.from_user.id
        if user_id in data["blocked"]:
            return  # user diblokir

        text = f"📩 *Pesan Masuk dari* @{msg.from_user.username} (ID: {user_id})"

        markup = InlineKeyboardMarkup()
        markup.row(
            InlineKeyboardButton("🔁 Balas Pesan", callback_data=f"reply_{user_id}"),
            InlineKeyboardButton("⛔ Blokir", callback_data=f"block_{user_id}")
        )
        markup.row(
            InlineKeyboardButton("🕊 Biarkan", callback_data="pass")
        )

        # Jika pesan foto
        if msg.content_type == "photo":
            file_id = msg.photo[-1].file_id
            main_bot.send_photo(
                DEVELOPER_ID,
                file_id,
                caption=text,
                parse_mode="Markdown",
                reply_markup=markup
            )
        else:
            main_bot.send_message(
                DEVELOPER_ID,
                text + f"\n\n{msg.text}",
                parse_mode="Markdown",
                reply_markup=markup
            )

    print(f"Child Bot Active → {bot_token}")
    bot.infinity_polling()


# ==========================================================
#            CALLBACK DARI BUTTON BOT OWNER
# ==========================================================
@main_bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):

    if not call.data:
        return

    # ------------------------
    # Tombol: Balas Pesan
    # ------------------------
    if call.data.startswith("reply_"):
        uid = int(call.data.replace("reply_", ""))

        main_bot.send_message(
            DEVELOPER_ID,
            f"Ketik balasan untuk user ID {uid}:"
        )

        # simpan id user yg mau dibalas
        data["reply_to"] = uid
        save_data()

    # ------------------------
    # Tombol: Blokir User
    # ------------------------
    elif call.data.startswith("block_"):
        uid = int(call.data.replace("block_", ""))
        if uid not in data["blocked"]:
            data["blocked"].append(uid)
            save_data()

        main_bot.send_message(DEVELOPER_ID, f"User {uid} berhasil diblokir.")

    elif call.data == "pass":
        main_bot.send_message(DEVELOPER_ID, "Pesan diabaikan.")


# ==========================================================
#      OWNER BALAS PESAN USER (REPLY SYSTEM)
# ==========================================================
@main_bot.message_handler(func=lambda m: "reply_to" in data)
def owner_reply(message):
    uid = data["reply_to"]

    # kirim balasan ke SEMUA child bot
    for token in data["bots"]:
        try:
            child = telebot.TeleBot(token)
            child.send_message(uid, f"📨 Balasan Owner:\n{message.text}")
        except:
            pass

    main_bot.send_message(DEVELOPER_ID, f"Pesan terkirim ke user {uid}.")

    del data["reply_to"]
    save_data()


# ==========================================================
#              COMMAND BOT UTAMA / DEVELOPER
# ==========================================================
def dev_only(msg):
    return msg.from_user.id == DEVELOPER_ID


# /shutdown
@main_bot.message_handler(commands=["shutdown"])
def shutdown(msg):
    if not dev_only(msg): return

    with open("shutdown.txt", "w") as f:
        f.write("shutdown")

    main_bot.reply_to(msg, "⚠️ Sistem dimatikan via shutdown.txt")


# /addbot TOKEN
@main_bot.message_handler(commands=["addbot"])
def addbot(msg):
    if not dev_only(msg): return

    parts = msg.text.split()
    if len(parts) != 2:
        return main_bot.reply_to(msg, "Contoh:\n/addbot 1234:ABCDEF")

    token = parts[1]
    data["bots"][token] = {"active": True}
    save_data()

    # jalankan bot baru
    threading.Thread(target=run_child_bot, args=(token,), daemon=True).start()

    main_bot.reply_to(msg, f"Bot berhasil ditambahkan:\n`{token}`", parse_mode="Markdown")


# /mybot
@main_bot.message_handler(commands=["mybot"])
def mybot(msg):
    if not dev_only(msg): return

    if not data["bots"]:
        return main_bot.reply_to(msg, "Belum ada bot yang connected.")

    text = "📌 *Daftar Bot Tersambung:*\n\n"
    for token in data["bots"]:
        text += f"• `{token}`\n"

    main_bot.reply_to(msg, text, parse_mode="Markdown")


# /editwelcome
@main_bot.message_handler(commands=["editwelcome"])
def editwelcome(msg):
    if not dev_only(msg): return

    new = msg.text.replace("/editwelcome", "").strip()
    if not new:
        return main_bot.reply_to(msg, "Contoh:\n/editwelcome Welcome!")

    data["welcome"] = new
    save_data()

    main_bot.reply_to(msg, "Welcome message berhasil di-update!")


# ==========================================================
#          AUTO START SEMUA CHILD BOT YANG ADA
# ==========================================================
for token in data["bots"]:
    threading.Thread(target=run_child_bot, args=(token,), daemon=True).start()


# ==========================================================
#                  RUN MAIN BOT
# ==========================================================
print("Main Bot Developer Running...")
main_bot.infinity_polling()
