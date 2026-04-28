import os
import json
import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ChatPermissions
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# ========== تنظیمات اولیه ==========
TOKEN = "8197345782:AAG7a6jblZ6TSjiB_xE0bzBRs71y46QaXhk"  # ⚠️ بعداً تغییر بده
ADMIN_IDS = []  # آیدی عددی مدیران اصلی (مثل 123456789)

# ========== دیتابیس پیشرفته (JSON) ==========
DATA_FILE = "group_settings.json"

def load_settings():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_settings(settings):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(settings, f, indent=4, ensure_ascii=False)

group_settings = load_settings()

def get_group_setting(chat_id, key, default=False):
    chat_id = str(chat_id)
    if chat_id not in group_settings:
        group_settings[chat_id] = {
            'anti_link': False,
            'anti_forward': False,
            'welcome': False,
            'chat_enabled': True,
            'lock_bots': False,
            'filter_words': [],
            'welcome_text': "👋 خوش آمدید {name} عزیز!\nبه گروه خوش آمدید.\n📢 @hasib_dark_hm786"
        }
        save_settings(group_settings)
    return group_settings[chat_id].get(key, default)

def set_group_setting(chat_id, key, value):
    chat_id = str(chat_id)
    if chat_id not in group_settings:
        get_group_setting(chat_id, key)
    group_settings[chat_id][key] = value
    save_settings(group_settings)

# ========== توابع کمکی ==========
async def is_admin(update: Update, user_id: int) -> bool:
    try:
        member = await update.effective_chat.get_member(user_id)
        return member.status in ['administrator', 'creator']
    except:
        return False

async def log_action(update: Update, action: str):
    print(f"[{datetime.now()}] {action}")

# ========== منوی اصلی ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # فقط در پیوی استفاده می‌شود یا اگر ادمین است
    keyboard = [
        [InlineKeyboardButton("🔗 ضد لینک", callback_data='menu_anti_link'),
         InlineKeyboardButton("📎 ضد فوروارد", callback_data='menu_anti_forward')],
        [InlineKeyboardButton("👋 پیام خوش‌آمدید", callback_data='menu_welcome'),
         InlineKeyboardButton("🤖 ضد بات", callback_data='menu_anti_bot')],
        [InlineKeyboardButton("🔒 قفل چت", callback_data='menu_chat_lock'),
         InlineKeyboardButton("🚫 فیلتر کلمات", callback_data='menu_filter_words')],
        [InlineKeyboardButton("📊 وضعیت گروه", callback_data='menu_status'),
         InlineKeyboardButton("ℹ️ درباره سازنده", callback_data='about')]
    ]
    
    text = "🤖 **ربات مدیریت گروه پیشرفته**\n\n"
    text += "👨‍💻 سازنده: **لورد حسیب دارک HM**\n"
    text += "📢 کانال: [@hasib_dark_hm786](https://t.me/hasib_dark_hm786)\n\n"
    text += "⚠️ *توجه: فقط ادمین‌ها می‌توانند تنظیمات را تغییر دهند*"
    
    await update.message.reply_text(text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(keyboard))

# ========== مدیریت ضد لینک ==========
async def anti_link_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, query):
    chat_id = query.message.chat_id
    if not await is_admin(update, query.from_user.id):
        await query.answer("❌ فقط ادمین می‌تواند تنظیمات را تغییر دهد!", show_alert=True)
        return
    
    status = get_group_setting(chat_id, 'anti_link')
    keyboard = [
        [InlineKeyboardButton("✅ فعال کردن", callback_data='set_anti_link_on')],
        [InlineKeyboardButton("❌ غیرفعال کردن", callback_data='set_anti_link_off')],
        [InlineKeyboardButton("🔙 بازگشت", callback_data='back_to_main')]
    ]
    text = f"🔗 **مدیریت ضد لینک**\nوضعیت فعلی: {'فعال ✅' if status else 'غیرفعال ❌'}\n\nدر صورت فعال بودن، هر لینکی حذف می‌شود."
    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(keyboard))

async def set_anti_link(update: Update, context: ContextTypes.DEFAULT_TYPE, query, value):
    chat_id = query.message.chat_id
    set_group_setting(chat_id, 'anti_link', value)
    status_text = "فعال ✅" if value else "غیرفعال ❌"
    await query.answer(f"ضد لینک {status_text} شد")
    
    keyboard = [[InlineKeyboardButton("🔙 بازگشت به منوی ضد لینک", callback_data='menu_anti_link')]]
    await query.edit_message_text(f"✅ ضد لینک با موفقیت {status_text} شد.", reply_markup=InlineKeyboardMarkup(keyboard))

# ========== مدیریت پیام خوش‌آمدید ==========
async def welcome_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, query):
    chat_id = query.message.chat_id
    if not await is_admin(update, query.from_user.id):
        await query.answer("❌ فقط ادمین می‌تواند تنظیمات را تغییر دهد!", show_alert=True)
        return
    
    status = get_group_setting(chat_id, 'welcome')
    current_text = get_group_setting(chat_id, 'welcome_text')
    keyboard = [
        [InlineKeyboardButton("✅ فعال کردن", callback_data='set_welcome_on')],
        [InlineKeyboardButton("❌ غیرفعال کردن", callback_data='set_welcome_off')],
        [InlineKeyboardButton("✏️ ویرایش متن خوش‌آمدید", callback_data='edit_welcome_text')],
        [InlineKeyboardButton("🔙 بازگشت", callback_data='back_to_main')]
    ]
    text = f"👋 **مدیریت پیام خوش‌آمدید**\nوضعیت: {'فعال ✅' if status else 'غیرفعال ❌'}\n\nمتن فعلی:\n`{current_text[:100]}...`"
    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(keyboard))

async def set_welcome(update: Update, context: ContextTypes.DEFAULT_TYPE, query, value):
    chat_id = query.message.chat_id
    set_group_setting(chat_id, 'welcome', value)
    await query.answer(f"پیام خوش‌آمدید {'فعال' if value else 'غیرفعال'} شد")
    
    keyboard = [[InlineKeyboardButton("🔙 بازگشت به منوی خوش‌آمدید", callback_data='menu_welcome')]]
    await query.edit_message_text(f"✅ پیام خوش‌آمدید {'فعال' if value else 'غیرفعال'} شد.", reply_markup=InlineKeyboardMarkup(keyboard))

# ========== مدیریت قفل چت ==========
async def chat_lock_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, query):
    chat_id = query.message.chat_id
    if not await is_admin(update, query.from_user.id):
        await query.answer("❌ فقط ادمین می‌تواند تنظیمات را تغییر دهد!", show_alert=True)
        return
    
    status = get_group_setting(chat_id, 'chat_enabled')
    keyboard = [
        [InlineKeyboardButton("🔓 باز کردن چت", callback_data='set_chat_on')],
        [InlineKeyboardButton("🔒 بستن چت", callback_data='set_chat_off')],
        [InlineKeyboardButton("🔙 بازگشت", callback_data='back_to_main')]
    ]
    text = f"💬 **مدیریت چت گروه**\nوضعیت فعلی: {'باز 🔓' if status else 'بسته 🔒'}\n\nدر صورت بسته شدن، اعضا نمی‌توانند پیام بفرستند."
    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(keyboard))

async def set_chat_lock(update: Update, context: ContextTypes.DEFAULT_TYPE, query, value):
    chat_id = query.message.chat_id
    set_group_setting(chat_id, 'chat_enabled', value)
    
    # اعمال محدودیت واقعی در گروه
    if not value:
        await context.bot.set_chat_permissions(chat_id, ChatPermissions(can_send_messages=False))
        await query.answer("چت گروه بسته شد 🔒")
    else:
        await context.bot.set_chat_permissions(chat_id, ChatPermissions(can_send_messages=True))
        await query.answer("چت گروه باز شد 🔓")
    
    keyboard = [[InlineKeyboardButton("🔙 بازگشت به منوی قفل چت", callback_data='menu_chat_lock')]]
    await query.edit_message_text(f"✅ چت گروه {'باز 🔓' if value else 'بسته 🔒'} شد.", reply_markup=InlineKeyboardMarkup(keyboard))

# ========== وضعیت گروه ==========
async def status_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, query):
    chat_id = query.message.chat_id
    settings = group_settings.get(str(chat_id), {})
    
    text = "📊 **وضعیت تنظیمات گروه**\n\n"
    text += f"🔗 ضد لینک: {'✅ فعال' if settings.get('anti_link') else '❌ غیرفعال'}\n"
    text += f"📎 ضد فوروارد: {'✅ فعال' if settings.get('anti_forward') else '❌ غیرفعال'}\n"
    text += f"👋 خوش‌آمدید: {'✅ فعال' if settings.get('welcome') else '❌ غیرفعال'}\n"
    text += f"💬 چت گروه: {'🔓 باز' if settings.get('chat_enabled') else '🔒 بسته'}\n"
    text += f"🤖 ضد بات: {'✅ فعال' if settings.get('lock_bots') else '❌ غیرفعال'}\n"
    text += f"🚫 فیلتر کلمات: {len(settings.get('filter_words', []))} کلمه\n\n"
    text += "📢 @hasib_dark_hm786"
    
    keyboard = [[InlineKeyboardButton("🔙 بازگشت", callback_data='back_to_main')]]
    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(keyboard))

# ========== درباره سازنده ==========
async def about(update: Update, context: ContextTypes.DEFAULT_TYPE, query):
    text = "🤖 **ربات مدیریت گروه پیشرفته**\n\n"
    text += "👨‍💻 **سازنده:** لورد حسیب دارک HM\n"
    text += "📢 **کانال:** [@hasib_dark_hm786](https://t.me/hasib_dark_hm786)\n\n"
    text += "⚡ **قابلیت‌ها:**\n"
    text += "• ضد لینک خودکار\n"
    text += "• ضد فوروارد پیام\n"
    text += "• پیام خوش‌آمدید قابل تنظیم\n"
    text += "• قفل/باز کردن چت گروه\n"
    text += "• اخراج خودکار بات‌ها\n"
    text += "• فیلتر کلمات ممنوع\n"
    text += "• تنظیمات جداگانه برای هر گروه\n\n"
    text += "💎 **نسخه:** 3.0 پیشرفته"
    
    keyboard = [[InlineKeyboardButton("🔙 بازگشت", callback_data='back_to_main')]]
    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(keyboard))

# ========== فیلتر پیام‌ها (هسته اصلی) ==========
async def filter_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    
    # ادمین‌ها و خود ربات را نادیده بگیر
    if await is_admin(update, user_id) or user_id == context.bot.id:
        return
    
    # بررسی قفل چت
    if not get_group_setting(chat_id, 'chat_enabled'):
        await update.message.delete()
        return
    
    # ضد لینک
    if get_group_setting(chat_id, 'anti_link') and update.message.text:
        text_lower = update.message.text.lower()
        if 'http://' in text_lower or 'https://' in text_lower or 't.me/' in text_lower or '.com' in text_lower or '.ir' in text_lower:
            await update.message.delete()
            await update.message.reply_text("🚫 **لینک ارسال ممنوع است!**\n📢 @hasib_dark_hm786", parse_mode='Markdown')
            return
    
    # ضد فوروارد
    if get_group_setting(chat_id, 'anti_forward') and update.message.forward_date:
        await update.message.delete()
        await update.message.reply_text("📎 **فوروارد پیام ممنوع است!**", parse_mode='Markdown')
        return
    
    # ضد بات
    if get_group_setting(chat_id, 'lock_bots') and update.message.from_user.is_bot:
        await update.message.delete()
        await context.bot.ban_chat_member(chat_id, user_id)
        await update.message.reply_text(f"🤖 بات {update.message.from_user.first_name} اخراج شد!")
        return
    
    # فیلتر کلمات
    bad_words = get_group_setting(chat_id, 'filter_words')
    if bad_words and update.message.text:
        text_lower = update.message.text.lower()
        for word in bad_words:
            if word.lower() in text_lower:
                await update.message.delete()
                await update.message.reply_text(f"🚫 **کلمه ممنوعه '{word}' ارسال شد!**\nپیام شما حذف شد.", parse_mode='Markdown')
                return

# ========== پیام خوش‌آمدید ==========
async def welcome_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not get_group_setting(chat_id, 'welcome'):
        return
    
    if update.message.new_chat_members:
        for member in update.message.new_chat_members:
            if member.id != context.bot.id:
                welcome_text = get_group_setting(chat_id, 'welcome_text')
                welcome_text = welcome_text.replace('{name}', member.first_name)
                welcome_text += f"\n\n📢 @hasib_dark_hm786"
                await update.message.reply_text(welcome_text)

# ========== هندلر اصلی دکمه‌ها ==========
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data == 'back_to_main':
        await start(update, context)
    
    elif data == 'menu_anti_link':
        await anti_link_menu(update, context, query)
    elif data == 'set_anti_link_on':
        await set_anti_link(update, context, query, True)
    elif data == 'set_anti_link_off':
        await set_anti_link(update, context, query, False)
    
    elif data == 'menu_welcome':
        await welcome_menu(update, context, query)
    elif data == 'set_welcome_on':
        await set_welcome(update, context, query, True)
    elif data == 'set_welcome_off':
        await set_welcome(update, context, query, False)
    
    elif data == 'menu_chat_lock':
        await chat_lock_menu(update, context, query)
    elif data == 'set_chat_on':
        await set_chat_lock(update, context, query, True)
    elif data == 'set_chat_off':
        await set_chat_lock(update, context, query, False)
    
    elif data == 'menu_status':
        await status_menu(update, context, query)
    
    elif data == 'about':
        await about(update, context, query)
    
    elif data == 'menu_anti_forward':
        await query.edit_message_text("📎 ضد فوروارد در حال توسعه...")
    elif data == 'menu_anti_bot':
        await query.edit_message_text("🤖 ضد بات در حال توسعه...")
    elif data == 'menu_filter_words':
        await query.edit_message_text("🚫 فیلتر کلمات در حال توسعه...")

# ========== اصلی ==========
def main():
    app = Application.builder().token(TOKEN).build()
    
    # هندلرها
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_message))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, filter_messages))
    
    print("✅ ربات پیشرفته با موفقیت روشن شد...")
    print("📊 منتظر پیام‌ها هستم...")
    
    app.run_polling()

if __name__ == '__main__':
    main()