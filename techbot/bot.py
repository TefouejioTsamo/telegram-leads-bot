import os
import telebot
from telebot import types
from dotenv import load_dotenv
import sqlite3

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN = int(os.getenv("ADMIN"))
bot = telebot.TeleBot(BOT_TOKEN)

def create_table():
    conn = sqlite3.connect("leads.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS administrators 
                (telegram_users text,
                  clients_name text,
                  project_details text,
                   budget text)""")
    print("connected successfully")
    conn.commit()

@bot.message_handler(commands=['start'])
def send_welcome(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton("📚 About Me")
    btn2 = types.KeyboardButton("💻 My Services")
    btn3 = types.KeyboardButton("📝 Register")
    btn4 = types.KeyboardButton("👮‍♂️ Administrator")
    markup.add(btn1, btn2, btn3, btn4)
    create_table()
    bot.send_message(message.chat.id, "Welcome! Choose an option: ", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == "📚 About Me")
def about_me(message):
    bot.reply_to(message, "I am a Python developer and Computer Science student building custom Telegram bots!")

@bot.message_handler(func=lambda message: message.text == "💻 My Services")
def my_services(message):
    bot.reply_to(message, "I build:\n• Custom Telegram Bots\n• Web Scrapers\n• Task Automation Scripts")

@bot.message_handler(func=lambda message: message.text == "📝 Register")
def start_qoute(message):
    msg = bot.send_message(message.chat.id, "Great let's get started.\n\n 1️⃣ What is your *name* ?", parse_mode="Markdown")
    bot.register_next_step_handler(msg, get_name)

def get_name(message):
    client_name = message.text
    msg = bot.send_message(message.chat.id, f"Great nice to meat you {client_name}.\n\n 2️⃣ Briefly describe the *bot or script* you need:", parse_mode="Markdown")
    bot.register_next_step_handler(msg, get_project, client_name)

def get_project(message, client_name):
    project_details = message.text
    msg = bot.send_message(message.chat.id, "3️⃣ What is your estimated *budget* (e.g.., $50, $100)?", parse_mode="Markdown")
    bot.register_next_step_handler(msg, save_lead, client_name, project_details)

def save_lead(message, client_name, project_details):
    budget = message.text
    user_name = message.from_user.username or "no user name"
    t = sqlite3.connect("leads.db")
    c = t.cursor()
    try:
        c.execute("INSERT INTO administrators VALUES (?,?,?,?)", (user_name, client_name, project_details, budget))
    except Exception as e:
        print(e)

    t.commit()
    t.close()
    bot.send_message(message.chat.id, "✅*Thank you! your request has been saved*.\n your project will be review and you will be notify", parse_mode="Markdown")
    # Instant notification sent ONLY to you!
    admin_alert = (
        "🚨 *NEW FREELANCE LEAD!* 🚨\n\n"
        f"👤 *Name:* {client_name} (@{user_name})\n"
        f"📝 *Project:* {project_details}\n"
        f"💰 *Budget:* {budget}"
    )
    bot.send_message(ADMIN, admin_alert, parse_mode="Markdown")

@bot.message_handler(func=lambda message: message.text == "👮‍♂️ Administrator")
def view_info(message):
    if message.from_user.id != ADMIN:
        bot.reply_to(message,"⛔Access denied. Admin only")
        return
    conn = sqlite3.connect("leads.db")
    c = conn.cursor()
    c.execute("SELECT * FROM administrators")
    rows = c.fetchall()
    if not rows:
        bot.send_message(message.chat.id, "No info Yet")
        return
    report = "*💾 saved client leads:*\n\n"
    for row in rows:
        report += f"{row[0]}|{row[1]}|{row[2]}|{row[3]}\n\n"
    bot.send_message(message.chat.id, report, parse_mode="Markdown")


@bot.message_handler(func=lambda message: True)
def fallback_reply(message):
    bot.reply_to(message, "I didn't understand that. Please use the menu buttons below or type /start.")

print("Bot with menu is running... Press Ctrl+C to stop.")
bot.infinity_polling()



