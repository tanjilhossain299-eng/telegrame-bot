import telebot
from telebot import types
import time
import os
from google import genai
from google.genai import types as genai_types

# ১. এখানে আপনার নতুন API Key টি বসান
API_KEY = "YOUR_NEW_API_KEY_HERE" 
client = genai.Client(api_key=API_KEY)

# ২. আপনার টেলিগ্রাম বটের টোকেন
API_TOKEN = '8913976970:AAGYaSS4RPCbLBODPS0Knl8rUgN9boMhuVo'
bot = telebot.TeleBot(API_TOKEN)

user_data = {}

# (আপনার আগের ডাটাবেজ লিস্টটি এখানে আগের মতোই থাকবে)
INITIAL_ACCOUNTS = """[আপনার আগের লিস্টটি এখানে বসিয়ে দিন]"""

def load_initial_accounts(chat_id):
    lines = [line.strip() for line in INITIAL_ACCOUNTS.split('\n') if line.strip()]
    user_data[chat_id] = {
        'list': lines,
        'index': 0,
        'waiting_for_serial': False
    }

def get_mail_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("🆕 New Account")
    btn2 = types.KeyboardButton("🔢 Search Serial")
    markup.row(btn1, btn2)
    return markup

def parse_and_send_account(chat_id, account_text, serial_num):
    if '\t' in account_text:
        email, password = account_text.split('\t', 1)
    else:
        email = account_text
        password = "Not Found"
        
    response = f"🔢 serial number : {serial_num}\n\n"
    response += f"🔐 Account: `{email.strip()}`\n"
    response += f" Password : `{password.strip()}`"
    bot.send_message(chat_id, response, parse_mode="Markdown", reply_markup=get_mail_keyboard())

def get_ai_response(user_prompt):
    try:
        model = "gemini-3-flash-preview"
        system_instruction = (
            "You are a link generator assistant. Provide official website or Google Play Store links only. "
            "Format: 🌐 **অফিশিয়াল লিঙ্ক:** [URL] | 🤖 **গুগল প্লে স্টোর:** [URL]"
        )
        generate_content_config = genai_types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.3
        )
        response = client.models.generate_content(
            model=model,
            contents=user_prompt,
            config=generate_content_config,
        )
        return response.text if response.text else "⚠️ কোনো লিঙ্ক পাওয়া যায়নি।"
    except Exception as e:
        return "❌ লিঙ্ক প্রসেস করতে সমস্যা হচ্ছে।"

@bot.message_handler(commands=['start'])
def send_welcome(message):
    load_initial_accounts(message.chat.id)
    bot.reply_to(message, "স্বাগতম! আমি প্রস্তুত।", reply_markup=get_mail_keyboard())

@bot.message_handler(content_types=['text'])
def handle_text(message):
    chat_id = message.chat.id
    if chat_id not in user_data: load_initial_accounts(chat_id)
    
    if message.text == "🆕 New Account":
        curr = user_data[chat_id]['index']
        accounts = user_data[chat_id]['list']
        if curr < len(accounts):
            parse_and_send_account(chat_id, accounts[curr], curr + 1)
            user_data[chat_id]['index'] += 1
        else:
            bot.send_message(chat_id, "সব শেষ!")
    else:
        # AI লিঙ্ক সার্চ
        ai_reply = get_ai_response(message.text)
        bot.send_message(chat_id, ai_reply, parse_mode="Markdown")

bot.polling(none_stop=True)