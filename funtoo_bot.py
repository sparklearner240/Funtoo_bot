# 📌 Funtoo Bot — Full All-in-One Python Telegram Bot
# ⚡ Gemini AI + Games + Tools + Points + Image + Stats
# 👨‍💻 Paste your TELEGRAM_BOT_TOKEN and GEMINI_API_KEY below

import os
import json
import random
import wikipedia
import google.generativeai as genai
from googletrans import Translator
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# 🔑 Add your keys safely here
TELEGRAM_BOT_TOKEN = "7958872430:AAHhqN1uGMTvGC5pQ97oI5BGBf1XGJow49k"
GEMINI_API_KEY = "AIzaSyAKY4hBcYO5cQosYZZbJ--LXMy3hdQAe9c"

# 🧠 Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

# 📁 User Data
USERS_FILE = "users.json"
users = {}
translator = Translator()

# Load/Save users
def load_users():
    global users
    try:
        with open(USERS_FILE, "r") as f:
            users = json.load(f)
    except:
        users = {}

def save_users():
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

def get_user(uid):
    if str(uid) not in users:
        users[str(uid)] = {"points":0, "memory":[]}
    return users[str(uid)]

def update_points(uid, pts):
    user = get_user(uid)
    user["points"] += pts
    save_users()

def top_users():
    rank = sorted(users.items(), key=lambda x: x[1]["points"], reverse=True)[:10]
    return "\n".join([f"🏅 {i+1}. {uid} — {data['points']} 💰" for i,(uid,data) in enumerate(rank)])

# 🎮 Games helpers
def spin_wheel():
    prize = random.choice([0,5,10,15,20,50])
    return prize

def quiz_question():
    qas = [
        ("Who is the father of computers?", "Charles Babbage"),
        ("Capital of India?", "New Delhi"),
        ("2 + 2 = ?", "4"),
        ("Color of sky?", "Blue")
    ]
    return random.choice(qas)

def guess_number():
    return random.randint(1,10)

def random_quote():
    quotes = [
        "💡 Success is no accident.",
        "🌟 Hard work beats talent.",
        "🔥 Believe in yourself!"
    ]
    return random.choice(quotes)

# 🤖 Start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    get_user(uid)
    keyboard = [
        [InlineKeyboardButton("🤖 AI Chat", callback_data="chat")],
        [InlineKeyboardButton("🎯 Spin", callback_data="spin"),
         InlineKeyboardButton("🧠 Quiz", callback_data="quiz"),
         InlineKeyboardButton("🔢 Guess", callback_data="guess")],
        [InlineKeyboardButton("🏆 Points", callback_data="points"),
         InlineKeyboardButton("📸 Image", callback_data="image"),
         InlineKeyboardButton("🧰 Tools", callback_data="tools")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "👋 Welcome to *FUNTOO BOT!* \nChat, Play, Create & Earn points 🏆",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

# 🔘 Inline buttons
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    user = get_user(uid)
    data = query.data

    if data == "chat":
        await query.edit_message_text("🤖 Chat mode activated! Type your message.")
    elif data == "spin":
        prize = spin_wheel()
        update_points(uid, prize)
        await query.edit_message_text(f"🎯 You spun the wheel & won {prize} points!\n🏆 Total: {user['points']}")
    elif data == "quiz":
        q,a = quiz_question()
        context.user_data["quiz_answer"] = a.lower()
        await query.edit_message_text(f"🧠 Quiz: {q}\n(Type your answer below)")
    elif data == "guess":
        num = guess_number()
        context.user_data["guess_number"] = num
        await query.edit_message_text("🔢 Guess a number between 1-10 👇")
    elif data == "points":
        await query.edit_message_text(f"🏆 Your total points: {user['points']}")
    elif data == "image":
        await query.edit_message_text("🖼️ Type your prompt and AI will generate an image (placeholder).")
    elif data == "tools":
        await query.edit_message_text(
            "🧰 Tools:\n/wiki <topic> - Wikipedia\n/trans <lang> <text> - Translate\n/quote - Random Quote"
        )

# 💬 Handle text messages
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text
    user = get_user(uid)

    # ✅ Quiz check
    if "quiz_answer" in context.user_data:
        ans = context.user_data.pop("quiz_answer")
        if text.lower() == ans:
            update_points(uid,10)
            await update.message.reply_text(f"✅ Correct! +10 points 🏆 (Total {user['points']})")
        else:
            await update.message.reply_text(f"❌ Wrong! Correct answer: {ans}")
        return

    # ✅ Guess number
    if "guess_number" in context.user_data:
        num = context.user_data.pop("guess_number")
        try:
            guess = int(text)
            if guess == num:
                update_points(uid,15)
                await update.message.reply_text(f"🎉 Perfect guess! +15 points 🏆 Total {user['points']}")
            else:
                await update.message.reply_text(f"😅 Nope! Number was {num}")
        except:
            await update.message.reply_text("⚠️ Enter a number 1-10")
        return

    # ✅ Tools
    if text.startswith("/wiki"):
        topic = text.replace("/wiki","").strip()
        try:
            summary = wikipedia.summary(topic,sentences=2)
            await update.message.reply_text(f"📚 {summary}")
        except:
            await update.message.reply_text("❌ Topic not found!")
        return
    if text.startswith("/trans"):
        parts = text.split(" ",2)
        if len(parts)<3:
            await update.message.reply_text("📝 Example: /trans en Namaste Duniya")
            return
        lang = parts[1]; msg = parts[2]
        translated = translator.translate(msg,dest=lang)
        await update.message.reply_text(f"🌍 {translated.text}")
        return
    if text.startswith("/quote"):
        await update.message.reply_text(random_quote())
        return

    # ✅ AI Image (placeholder)
    if "image" in text.lower():
        await update.message.reply_text(f"🖼️ (AI Image Placeholder for prompt: {text})")
        return

    # 🤖 AI Chat via Gemini
    try:
        user["memory"].append(text)
        if len(user["memory"])>5:
            user["memory"]=user["memory"][-5:]
        prompt = "\n".join(user["memory"])
        response = model.generate_content(prompt)
        reply = response.text if response else "🤖 Sorry, I couldn't reply."
        await update.message.reply_text(reply)
    except Exception as e:
        await update.message.reply_text(f"⚠️ Error: {e}")

# 🏁 Main
if __name__=="__main__":
    load_users()
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    print("🚀 Funtoo Bot running...")
    app.run_polling()
