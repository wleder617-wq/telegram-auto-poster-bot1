import logging
import asyncio
import os
import random
import string
import json
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, MessageHandler, 
    PreCheckoutQueryHandler, filters, ContextTypes
)
from telegram.error import Forbidden
from pyrogram import Client, filters as pyro_filters
from pyrogram.types import Message
from pyrogram.errors import FloodWait, UserNotParticipant, SessionPasswordNeeded, PhoneCodeInvalid, PhoneCodeExpired

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

SESSION_DIR = os.path.join(os.getcwd(), "sessions")
os.makedirs(SESSION_DIR, exist_ok=True)

DATA_FILE = "bot_data.json"

# =================================================================
# ⚙️ Basic data section and bot token
# =================================================================
BOT_TOKEN = os.environ["BOT_TOKEN"]
OWNER_ID = int(os.getenv("OWNER_ID", "6891530912"))
DEVELOPER_USER = os.getenv("DEVELOPER_USER", "@Nnisa14")
SOURCE_CHANNEL = os.getenv("SOURCE_CHANNEL", "@Nnisa14")

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]      
# =================================================================

PM_CONVERSATIONS = {}

# =================================================================
# 🖼️ Static image and new emoji
# =================================================================
IMAGE_URL = os.path.join(os.path.dirname(__file__), "1786619829554.png")

# Map to replace old emoji with new (for use in texts)
EMOJI_MAP = {
    "«": "➡️",
    "»": "⬅️",
    "⭐️": "✨",
    "⭐": "✨",
    "🌙": "🌜",
    "✅": "✔️",
    "❌": "✖️",
    "⚠️": "❗",
    "📊": "📈",
    "👤": "🧑",
    "🗑": "🗑️",
    "ℹ️": "ℹ️",
    "🛒": "🛍️",
    "🔑": "🔐",
    "⏰": "⏳",
    "📱": "📲",
    "⚙️": "⚙️",
    "🎉": "🎉",
    "❓": "❓",
    "🔄": "🔄",
    "🔙": "🔙",
    "📨": "📨",
    "📤": "📤",
    "📥": "📥",
    "📁": "📁",
    "📂": "📂",
    "📝": "📝",
    "📌": "📌",
    "🔔": "🔔",
    "🔕": "🔕",
    "💬": "💬",
    "💭": "💭",
    "🌐": "🌐",
    "🏷️": "🏷️",
    "🔗": "🔗",
    "📎": "📎",
    "📋": "📋",
    "📖": "📖",
    "📚": "📚",
    "📢": "📢",
    "📣": "📣",
    "🔊": "🔊",
    "🔇": "🔇",
    "🎯": "🎯",
    "🏆": "🏆",
    "🥇": "🥇",
    "🥈": "🥈",
    "🥉": "🥉",
    "💎": "💎",
    "🌟": "🌟",
    "💫": "💫",
    "✨": "✨",
    "🔥": "🔥",
    "⚡": "⚡",
    "💡": "💡",
    "🧩": "🧩",
    "🛠️": "🛠️",
    "🔧": "🔧",
    "🔨": "🔨",
    "⚒️": "⚒️",
    "🖥️": "🖥️",
    "💻": "💻",
    "⌨️": "⌨️",
    "🖱️": "🖱️",
    "🖨️": "🖨️",
    "📡": "📡",
    "📶": "📶",
    "📳": "📳",
    "📴": "📴",
    "🔋": "🔋",
    "🪫": "🪫",
    "🔌": "🔌",
    "💾": "💾",
    "💿": "💿",
    "📀": "📀",
    "🧲": "🧲",
    "🧮": "🧮",
    "🧰": "🧰",
    "🧱": "🧱",
    "🧊": "🧊",
    "🧬": "🧬",
    "🧫": "🧫",
    "🧪": "🧪",
    "🧹": "🧹",
    "🧺": "🧺",
    "🧻": "🧻",
    "🧼": "🧼",
    "🧽": "🧽",
    "🧾": "🧾",
    "🧿": "🧿",
}

def replace_emojis(text: str) -> str:
    'Replace the old emoji with the new one in the text'
    for old, new in EMOJI_MAP.items():
        text = text.replace(old, new)
    return text

def format_text(text: str) -> str:
    '\n    Format the text as a real quote using <blockquote> while preserving internal formatting.\n    '
    text = replace_emojis(text)
    # Use a real blockquote in HTML
    return f"<blockquote>{text}</blockquote>"

# =================================================================
# ⚡ Advanced send function with image and quote
# =================================================================
async def send_photo_message(
    chat_id: int,
    text: str,
    parse_mode: str = None,
    reply_markup=None,
    context: ContextTypes.DEFAULT_TYPE = None,
    use_photo: bool = False,
    **kwargs
):
    'Send a message containing a static image + formatted text (quote + new emoji) + buttons'
    if context is None:
        logging.error("context is required for send_photo_message")
        return
    try:
        formatted_text = format_text(text)
        # Use HTML by default to display the quote
        if parse_mode is None:
            parse_mode = 'HTML'
        if use_photo:
            await context.bot.send_photo(
                chat_id=chat_id,
                photo=IMAGE_URL,
                caption=formatted_text,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                **kwargs
            )
        else:
            await context.bot.send_message(
                chat_id=chat_id,
                text=formatted_text,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                **kwargs
            )
    except Forbidden:
        alert_text = f"⚠️ New ban alert:\n\n• User: `{chat_id}`\n• Status: blocked the bot."
        for admin_id in ADMINS:
            try: await context.bot.send_message(chat_id=admin_id, text=alert_text, parse_mode="Markdown")
            except: pass
    except Exception as e:
        logging.error(f"Error sending photo message to {chat_id}: {e}")

# =================================================================
# 🛡️ safe_send_message function (for plain text messages)
# =================================================================
async def safe_send_message(context: ContextTypes.DEFAULT_TYPE, user_id: int, text: str, parse_mode: str = None, reply_markup=None):
    'Send a secure message with the image and the quote'
    try:
        await send_photo_message(user_id, text, parse_mode, reply_markup, context=context)
        return True
    except Forbidden:
        alert_text = f"⚠️ New ban alert:\n\n• User: `{user_id}`\n• Status: blocked the bot."
        for admin_id in ADMINS:
            try: await context.bot.send_message(chat_id=admin_id, text=alert_text, parse_mode="Markdown")
            except: pass
        return None
    except Exception as e:
        logging.error(f"Error sending message to {user_id}: {e}")
        return None

# =================================================================
# The rest of the original code with cosmetic changes everywhere
# =================================================================

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                for uid, udata in data.get("users", {}).items():
                    if "sub_expire" in udata and udata["sub_expire"]:
                        udata["sub_expire"] = datetime.fromisoformat(udata["sub_expire"])
                    if "texts" not in udata:
                        old_text = udata.get("text", "")
                        udata["texts"] = [old_text] if old_text else []
                    if "pm_reply_text" not in udata:
                        udata["pm_reply_text"] = 'The account owner is currently busy, leave your message and you will be replied to as soon as they are free.'
                    if "pm_auto_reply_enabled" not in udata:
                        udata["pm_auto_reply_enabled"] = False
                    if "night_mode_enabled" not in udata:
                        udata["night_mode_enabled"] = False
                    if "night_start" not in udata:
                        udata["night_start"] = None
                    if "night_end" not in udata:
                        udata["night_end"] = None

                ready_groups = data.get("ready_groups", {"super": [], "exchange": [], "other": []})
                custom_start_msg = data.get("custom_start_msg", None)
                star_prices = data.get("star_prices", {"1m": 50, "3m": 100, "6m": 150, "1y": 300})
                buyers = data.get("buyers", [])
                
                return (
                    data.get("users", {}), data.get("codes", {}), data.get("admins", [OWNER_ID]), 
                    data.get("channels", []), ready_groups, custom_start_msg, star_prices, buyers
                )
            except Exception as e:
                logging.error(f"Error loading data: {e}")
    return {}, {}, [OWNER_ID], [], {"super": [], "exchange": [], "other": []}, None, {"1m": 50, "3m": 100, "6m": 150, "1y": 300}, []

def save_data():
    serializable_users = {}
    for uid, udata in USERS_DATA.items():
        serializable_users[str(uid)] = udata.copy()
        if isinstance(serializable_users[str(uid)].get("sub_expire"), datetime):
            serializable_users[str(uid)]["sub_expire"] = serializable_users[str(uid)]["sub_expire"].isoformat()
            
    data = {
        "users": serializable_users,
        "codes": VALID_CODES,
        "admins": ADMINS,
        "channels": REQUIRED_CHANNELS,
        "ready_groups": READY_GROUPS,
        "custom_start_msg": CUSTOM_START_MSG,
        "star_prices": STAR_PRICES,
        "buyers": CODE_BUYERS
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

(USERS_DATA, VALID_CODES, ADMINS, REQUIRED_CHANNELS, 
 READY_GROUPS, CUSTOM_START_MSG, STAR_PRICES, CODE_BUYERS) = load_data()

if OWNER_ID not in ADMINS:
    ADMINS.append(OWNER_ID)
    save_data()

PYRO_SESSIONS = {}
ACTIVE_CLIENTS = {}

def is_subscribed(user_id):
    if int(user_id) in ADMINS:
        return True
    user = USERS_DATA.get(str(user_id)) or USERS_DATA.get(int(user_id), {})
    expire_date = user.get('sub_expire')
    if expire_date:
        if isinstance(expire_date, str):
            expire_date = datetime.fromisoformat(expire_date)
        if datetime.now() < expire_date:
            return True
    return False

async def check_force_join(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id):
    if not REQUIRED_CHANNELS or int(user_id) in ADMINS:
        return True
    
    unsubscribed = []
    for ch in REQUIRED_CHANNELS:
        try:
            member = await context.bot.get_chat_member(chat_id=ch, user_id=user_id)
            if member.status not in ['member', 'creator', 'administrator']:
                unsubscribed.append(ch)
        except Exception:
            unsubscribed.append(ch)
            
    if not unsubscribed:
        return True
        
    keyboard = []
    for idx, ch in enumerate(unsubscribed, start=1):
        clean_ch = ch.replace('https://t.me/', '').replace('t.me/', '').replace('@', '')
        keyboard.append([InlineKeyboardButton(f"📢 Subscribe to channel {idx}", url=f"https://t.me/{clean_ch}")])
    keyboard.append([InlineKeyboardButton('✅ Check subscription', callback_data="check_join", style="success")])
    
    msg = "You must subscribe to the bot's channels first to use it!"
    if update.message:
        await send_photo_message(update.effective_chat.id, msg, "HTML", InlineKeyboardMarkup(keyboard), context=context)
    elif update.callback_query:
        await send_photo_message(update.effective_chat.id, msg, "HTML", InlineKeyboardMarkup(keyboard), context=context)
    return False

def get_lang_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🌐 English", callback_data="lang_en", style="primary"),
         InlineKeyboardButton("🌐 Русский", callback_data="lang_ru", style="primary")],
        [InlineKeyboardButton("🌐 हिन्दी", callback_data="lang_hi", style="success"),
         InlineKeyboardButton("🌐 Español", callback_data="lang_es", style="success")]
    ])

def get_welcome_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton('🎫 Use a code to activate subscription', callback_data="use_code", style="success")],
        [InlineKeyboardButton('🆓 One-day free trial', callback_data="free_trial_confirm_page", style="success")],
        [InlineKeyboardButton('🛒 Buy a code with stars ⭐', callback_data="buy_stars_menu", style="success")]
    ])

def get_confirm_keyboard(action_type):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton('✅ Confirm operation', callback_data=f"confirm_{action_type}", style="success")],
        [InlineKeyboardButton('🔙 Back', callback_data="back_to_welcome", style="danger")]
    ])

def get_main_keyboard(user_id):
    user = USERS_DATA.get(str(user_id), {})
    is_running = user.get('is_running', False)
    night_active = user.get('night_mode_enabled', False)

    keyboard = [
        [InlineKeyboardButton('💬 Reply to groups', callback_data="auto_reply_group_menu", style="primary"),
         InlineKeyboardButton('💬 Private reply', callback_data="auto_reply_pm_menu", style="primary")],
        [InlineKeyboardButton('⚙️ Manage accounts', callback_data="manage_accs", style="success"),
         InlineKeyboardButton('📊 Statistics', callback_data="stats", style="danger")],
        [InlineKeyboardButton('⏰ Edit time', callback_data="edit_time", style="success")],
        [InlineKeyboardButton('📝 Manage templates', callback_data="manage_texts_menu", style="success")],
        [InlineKeyboardButton('📁 Manage groups', callback_data="manage_groups_menu", style="success"),
         InlineKeyboardButton('📂 Ready groups', callback_data="ready_groups_menu", style="primary")],
        [InlineKeyboardButton('🚀 Start posting' if not is_running else '⏳ Posting is currently running', callback_data="start_post", style="success"),
         InlineKeyboardButton('⏹️ Stop posting', callback_data="stop_post", style="danger")],
        [InlineKeyboardButton('🔐 Subscription info', callback_data="sub_info", style="primary")],
        [InlineKeyboardButton('🌜 Night rest mode' if not night_active else '🌜 Quiet mode (Enabled)', callback_data="night_sleep_mode", style="success"),
         InlineKeyboardButton('👨\u200d💻 Developer', url=f"https://t.me/{DEVELOPER_USER.replace('@','')}", style="danger")],
        [InlineKeyboardButton('📡 Source Channel', url=f"https://t.me/{SOURCE_CHANNEL.replace('@','')}", style="danger")],
    ]
    if int(user_id) in ADMINS:
        keyboard.append([InlineKeyboardButton('🎛️ Admin Control Panel', callback_data="admin_panel", style="success")])
    return InlineKeyboardMarkup(keyboard)

def get_pm_reply_keyboard(user_id):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton('✅ Enable private reply', callback_data="enable_pm_reply", style="success"),
         InlineKeyboardButton('❌ Disable private reply', callback_data="disable_pm_reply", style="danger")],
        [InlineKeyboardButton('✏️ Edit private reply template', callback_data="edit_pm_reply_text", style="primary")],
        [InlineKeyboardButton('📣 Private broadcast', callback_data="user_pm_broadcast", style="success")],
        [InlineKeyboardButton('🔙 Back to main menu', callback_data="back_main", style="danger")]
    ])

def get_texts_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton('➕ Add new template', callback_data="add_text", style="success")],
        [InlineKeyboardButton('📋 View and export templates', callback_data="view_texts", style="primary")],
        [InlineKeyboardButton('🗑️ Delete all templates', callback_data="clear_all_texts", style="danger")],
        [InlineKeyboardButton('🔙 Back', callback_data="back_main")]
    ])

def get_groups_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton('➕ Add group manually', callback_data="add_group_manual", style="primary")],
        [InlineKeyboardButton('📂 Fetch account groups', callback_data="list_account_groups_0", style="primary")],
        [InlineKeyboardButton('📂 Ready groups', callback_data="ready_groups_menu")],
        [InlineKeyboardButton('📋 View added groups', callback_data="view_groups", style="primary")],
        [InlineKeyboardButton('🗑️ Delete all groups', callback_data="clear_all_groups", style="danger")],
        [InlineKeyboardButton('🔙 Back', callback_data="back_main")]
    ])

def get_ready_groups_main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton('🔥 Supergroups', callback_data="view_ready_cat_super", style="success")],
        [InlineKeyboardButton('🔄 Exchange groups', callback_data="view_ready_cat_exchange", style="success")],
        [InlineKeyboardButton('📁 Other groups', callback_data="view_ready_cat_other", style="success")],
        [InlineKeyboardButton('🔙 Back', callback_data="back_main")]
    ])

def get_admin_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton('🎫 Create subscription code', callback_data="adm_gen_code", style="success"),
         InlineKeyboardButton('🔐 Subscription code info', callback_data="adm_code_info", style="success")],
        [InlineKeyboardButton('➕ Add subscription manually', callback_data="adm_add_sub_manual", style="success"),
         InlineKeyboardButton('➖ Remove manual subscription', callback_data="adm_delete_sub_manual", style="danger")],
        [InlineKeyboardButton('📈 Bot statistics', callback_data="adm_bot_stats", style="danger"),
         InlineKeyboardButton('⚙️ Configure /start message', callback_data="adm_start_msg_menu", style="primary")],
        [InlineKeyboardButton('⭐ Code prices by stars', callback_data="adm_star_prices_menu", style="success"),
         InlineKeyboardButton('🛍️ Code buyers list', callback_data="adm_view_buyers", style="primary")],
        [InlineKeyboardButton('📂 Manage ready-made groups', callback_data="adm_ready_groups_menu", style="primary"),
         InlineKeyboardButton('📢 Mandatory subscription', callback_data="adm_force_sub_menu", style="primary")],
        [InlineKeyboardButton('🛡️ Admins section', callback_data="adm_admins_menu", style="primary"),
         InlineKeyboardButton('✏️ Edit permissions (user/source)', callback_data="adm_edit_rights", style="success")],
        [InlineKeyboardButton('📣 Broadcast to users', callback_data="broadcast", style="success")],
        [InlineKeyboardButton('🔙 Back to main menu', callback_data="back_main", style="danger")]
    ])

def get_admin_sub_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton('➕ Add channel', callback_data="ch_add", style="success")],
        [InlineKeyboardButton('➖ Delete channel', callback_data="ch_del", style="danger")],
        [InlineKeyboardButton('📋 View channels', callback_data="ch_view", style="primary")],
        [InlineKeyboardButton('🔙 Back', callback_data="admin_panel")]
    ])

def get_admin_manage_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton('➕ Add admin', callback_data="admin_add", style="success")],
        [InlineKeyboardButton('➖ Remove admin', callback_data="admin_del", style="danger")],
        [InlineKeyboardButton('📋 View admins', callback_data="admin_view", style="primary")],
        [InlineKeyboardButton('🔙 Back', callback_data="admin_panel")]
    ])

def get_admin_ready_groups_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton('➕ Add new group', callback_data="adm_add_ready_group", style="success")],
        [InlineKeyboardButton('🗑️ View and delete groups', callback_data="adm_view_ready_groups", style="danger")],
        [InlineKeyboardButton('🔙 Back', callback_data="admin_panel")]
    ])

# =================================================================
# 🔄 Instant auto-reply section (for groups and private chats)
# =================================================================
def register_session_reply_handler(client: Client, user_id: str):
    @client.on_message(pyro_filters.group & pyro_filters.reply)
    async def session_auto_reply_handler(bot_client: Client, message: Message):
        try:
            me = await bot_client.get_me()
            if message.reply_to_message and message.reply_to_message.from_user and message.reply_to_message.from_user.id == me.id:
                user_data = USERS_DATA.get(str(user_id), {})
                auto_replies = user_data.get('auto_replies', {})
                msg_text = message.text.strip() if message.text else ""
                replied_post_text = message.reply_to_message.text or ""
                
                matched = False
                for key, data in auto_replies.items():
                    if msg_text == key or key == "*":
                        target_text_idx = data.get("text_index", "all")
                        if target_text_idx != "all":
                            try:
                                target_idx = int(target_text_idx)
                                user_texts = user_data.get('texts', [])
                                if 0 <= target_idx < len(user_texts):
                                    if user_texts[target_idx] not in replied_post_text:
                                        continue
                            except ValueError:
                                pass
                        
                        reply_content = data.get("reply", "")
                        if reply_content:
                            await message.reply_text(reply_content)
                            matched = True
                            break
                
                if not matched and "*" in auto_replies:
                    default_reply = auto_replies["*"].get("reply", "")
                    if default_reply:
                        await message.reply_text(default_reply)
        except Exception as e:
            logging.error(f"Error in group auto reply: {e}")

    @client.on_message(pyro_filters.private & ~pyro_filters.me)
    async def session_pm_auto_reply_handler(bot_client: Client, message: Message):
        try:
            if not message.from_user or message.from_user.is_bot:
                return

            user_data = USERS_DATA.get(str(user_id), {})
            if not user_data.get('pm_auto_reply_enabled', False):
                return
                
            pm_text = user_data.get('pm_reply_text', 'The account owner is currently busy, leave your message and you will be replied to as soon as they are free.')
            target_user_id = message.from_user.id
            key = f"{user_id}_{target_user_id}"
            now = datetime.now()

            if key not in PM_CONVERSATIONS:
                if pm_text:
                    await message.reply_text(pm_text)
                PM_CONVERSATIONS[key] = {
                    'start_time': now,
                    'first_reply_sent': True,
                    'three_min_alert_sent': False
                }
            else:
                conv = PM_CONVERSATIONS[key]
                if not conv['three_min_alert_sent']:
                    if now - conv['start_time'] >= timedelta(minutes=3):
                        await message.reply_text('Thank you for staying in touch. Please wait, the account owner will reply to you soon.')
                        conv['three_min_alert_sent'] = True
        except Exception as e:
            logging.error(f"Error in PM auto reply handler: {e}")

async def start_user_clients(user_id: str):
    user = USERS_DATA.get(str(user_id), {})
    accounts = user.get('accounts', [])
    
    for acc in accounts:
        phone = str(acc['phone'])
        if phone not in ACTIVE_CLIENTS:
            session_path = os.path.join(SESSION_DIR, phone)
            client = Client(name=session_path, api_id=API_ID, api_hash=API_HASH)
            try:
                await client.start()
                register_session_reply_handler(client, str(user_id))
                ACTIVE_CLIENTS[phone] = client
            except Exception as e:
                logging.error(f"Error starting client for {phone}: {e}")

async def user_pm_broadcast_worker(user_id: str, broadcast_text: str, context: ContextTypes.DEFAULT_TYPE):
    user = USERS_DATA.get(str(user_id), {})
    accounts = user.get('accounts', [])
    
    if not accounts:
        await safe_send_message(context, int(user_id), 'No accounts added for broadcasting in private chats.', parse_mode="HTML")
        return

    await safe_send_message(context, int(user_id), "Starting broadcast in accounts' private chats...", parse_mode="HTML")

    total_sent = 0
    total_failed = 0

    for acc in accounts:
        phone = str(acc['phone'])
        client = ACTIVE_CLIENTS.get(phone)
        
        if not client or not client.is_connected:
            session_path = os.path.join(SESSION_DIR, phone)
            client = Client(name=session_path, api_id=API_ID, api_hash=API_HASH)
            try:
                await client.start()
                register_session_reply_handler(client, str(user_id))
                ACTIVE_CLIENTS[phone] = client
            except Exception as e:
                logging.error(f"Failed to connect client {phone} for broadcast: {e}")
                continue

        try:
            async for dialog in client.get_dialogs():
                chat_type = str(dialog.chat.type).lower()
                if "private" in chat_type or "user" in chat_type:
                    if dialog.chat.is_self or dialog.chat.is_support:
                        continue
                    try:
                        await client.send_message(chat_id=dialog.chat.id, text=broadcast_text)
                        total_sent += 1
                        await asyncio.sleep(1.5)
                    except FloodWait as fw:
                        await asyncio.sleep(fw.value)
                        try:
                            await client.send_message(chat_id=dialog.chat.id, text=broadcast_text)
                            total_sent += 1
                        except:
                            total_failed += 1
                    except Exception:
                        total_failed += 1
        except Exception as e:
            logging.error(f"Broadcast error on account {phone}: {e}")

    await safe_send_message(
        context,
        int(user_id),
        f"Broadcast completed in private!\n\nSuccessful messages: `{total_sent}`\nFailed messages: `{total_failed}`",
        parse_mode="HTML"
    )

async def posting_worker(user_id, context: ContextTypes.DEFAULT_TYPE):
    str_user_id = str(user_id)
    
    while True:
        user = USERS_DATA.get(str_user_id)
        if not user or not user.get('is_running', False):
            break

        # Check night rest mode
        if user.get('night_mode_enabled', False):
            now_hour = datetime.now().hour
            start_h = user.get('night_start')
            end_h = user.get('night_end')
            
            if start_h is not None and end_h is not None:
                is_night = False
                if start_h > end_h:
                    if now_hour >= start_h or now_hour < end_h:
                        is_night = True
                else:
                    if start_h <= now_hour < end_h:
                        is_night = True
                        
                if is_night:
                    await asyncio.sleep(60)
                    continue

        accounts = user.get('accounts', [])
        groups = user.get('groups', [])
        texts = user.get('texts', [])
        interval = user.get('interval', 30)

        if not accounts or not groups or not texts:
            user['is_running'] = False
            save_data()
            await safe_send_message(
                context,
                int(user_id),
                'Posting was automatically stopped due to insufficient data (accounts, groups, or templates).',
                parse_mode="HTML"
            )
            break

        for acc in list(accounts):
            if not user.get('is_running', False):
                break

            phone = str(acc['phone'])
            client = ACTIVE_CLIENTS.get(phone)
            
            if not client or not client.is_connected:
                session_path = os.path.join(SESSION_DIR, phone)
                client = Client(name=session_path, api_id=API_ID, api_hash=API_HASH)
                try:
                    await client.start()
                    register_session_reply_handler(client, str_user_id)
                    ACTIVE_CLIENTS[phone] = client
                except Exception as e:
                    logging.error(f"Client connection error for {phone}: {e}")
                    continue

            try:
                for group in list(groups):
                    if not user.get('is_running', False):
                        break

                    target_chat = str(group).strip()
                    
                    if "t.me/+" in target_chat or "t.me/joinchat/" in target_chat:
                        try:
                            chat_obj = await client.join_chat(target_chat)
                            target_chat = chat_obj.id
                        except Exception:
                            continue
                    elif "t.me/" in target_chat:
                        target_chat = "@" + target_chat.split("t.me/")[1].replace("/", "")
                    elif target_chat.lstrip('-').isdigit():
                        target_chat = int(target_chat)

                    for text_to_send in texts:
                        if not user.get('is_running', False):
                            break
                        try:
                            await client.send_message(chat_id=target_chat, text=text_to_send)
                            await asyncio.sleep(1)
                        except FloodWait as fw:
                            await asyncio.sleep(fw.value)
                        except UserNotParticipant:
                            try:
                                await client.join_chat(target_chat)
                                await client.send_message(chat_id=target_chat, text=text_to_send)
                            except Exception:
                                pass
                        except Exception:
                            pass

            except Exception as e:
                logging.error(f"Posting error for {phone}: {e}")

        for _ in range(int(interval)):
            if not USERS_DATA.get(str_user_id, {}).get('is_running', False):
                break
            await asyncio.sleep(1)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    first_name = update.effective_user.first_name
    username = f"@{update.effective_user.username}" if update.effective_user.username else 'None'
    
    if not await check_force_join(update, context, int(user_id)): return

    if user_id not in USERS_DATA:
        USERS_DATA[user_id] = {
            'lang': None, 'sub_expire': datetime.now(),
            'accounts': [], 'groups': [], 'texts': [], 'interval': 30, 
            'is_running': False, 'auto_replies': {},
            'pm_reply_text': 'The account owner is currently busy, leave your message and you will be replied to as soon as they are free.',
            'pm_auto_reply_enabled': False,
            'night_mode_enabled': False,
            'night_start': None,
            'night_end': None
        }
        save_data()
        
        alert_msg = f"New user joined the bot:\n\nName: {first_name}\nID: `{user_id}`\nUsername: {username}"
        await safe_send_message(context, OWNER_ID, alert_msg, parse_mode="HTML")
            
        await send_photo_message(update.effective_chat.id, 'Please choose a language / Language:', "HTML", get_lang_keyboard(), context=context, use_photo=True)
    else:
        USERS_DATA[user_id]['is_running'] = False
        asyncio.create_task(start_user_clients(user_id))
        await show_appropriate_menu(update, context, int(user_id))

async def show_appropriate_menu(update, context, user_id):
    if not is_subscribed(user_id):
        msg = (
            "Sorry, you cannot use the bot's features; you must activate your subscription first.\\n\\n"
            f"Contact the developer: {DEVELOPER_USER}\n"
            'Or use an activation code:\\n'
            f"For bot subscription prices: {SOURCE_CHANNEL}"
        )
        if update.message: 
            await send_photo_message(update.effective_chat.id, msg, "HTML", get_welcome_keyboard(), context=context, use_photo=True)
        elif update.callback_query: 
            await send_photo_message(update.effective_chat.id, msg, "HTML", get_welcome_keyboard(), context=context, use_photo=True)
    else:
        msg = CUSTOM_START_MSG if CUSTOM_START_MSG else 'Main control menu:'
        p_mode = "HTML"  # Use HTML for all messages
        if update.message: 
            await send_photo_message(update.effective_chat.id, msg, p_mode, get_main_keyboard(user_id), context=context, use_photo=True)
        elif update.callback_query: 
            await send_photo_message(update.effective_chat.id, msg, p_mode, get_main_keyboard(user_id), context=context, use_photo=True)

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global DEVELOPER_USER, SOURCE_CHANNEL, CUSTOM_START_MSG
    query = update.callback_query
    
    # Ensure callback data exists
    if not query or not query.data:
        logging.warning("Callback query with no data received")
        return

    data = query.data
    logging.info(f"Callback data received: {data}")
    
    try:
        await query.answer()
    except Exception as e:
        logging.error(f"Error answering callback query: {e}")

    user_id = str(query.from_user.id)

    if data == "check_join":
        subscribed = await check_force_join(update, context, int(user_id))
        if subscribed:
            await query.answer("✅ Verified successfully! You're subscribed to the channels.", show_alert=True)
            try: await query.message.delete()
            except Exception: pass
            await show_appropriate_menu(update, context, int(user_id))
        else:
            await query.answer("❌ You haven't joined all channels yet. Please subscribe, then press again.", show_alert=True)
        return

    user = USERS_DATA.setdefault(user_id, {
        'lang': 'en', 'sub_expire': datetime.now(), 
        'accounts': [], 'groups': [], 'texts': [], 'interval': 30, 
        'is_running': False, 'auto_replies': {},
        'pm_reply_text': 'The account owner is currently busy, leave your message and you will be replied to as soon as they are free.', 
        'pm_auto_reply_enabled': False,
        'night_mode_enabled': False,
        'night_start': None,
        'night_end': None
    })

    # Helper function to edit the image caption while keeping the buttons
    async def edit_caption(text, reply_markup=None, parse_mode="HTML"):
        try:
            await query.edit_message_caption(
                caption=format_text(text),
                parse_mode=parse_mode,
                reply_markup=reply_markup
            )
        except Exception as e:
            logging.error(f"Error editing caption: {e}")

    if data.startswith("lang_"):
        user['lang'] = data.split("_")[1]
        save_data()
        await query.message.delete()
        await show_appropriate_menu(update, context, int(user_id))
        return

    if data == "free_trial_confirm_page":
        await edit_caption(
            'Are you sure you want to activate the one-day free trial?',
            get_confirm_keyboard("free_trial")
        )
    elif data == "confirm_free_trial":
        user['sub_expire'] = datetime.now() + timedelta(days=1)
        save_data()
        await edit_caption(
            'One-day free trial activated successfully!',
            get_main_keyboard(int(user_id))
        )
    elif data == "use_code":
        await edit_caption(
            'Send your subscription code or press Back:',
            InlineKeyboardMarkup([[InlineKeyboardButton('🔙 Back', callback_data="back_to_welcome")]])
        )
        context.user_data['action'] = 'entering_code'
    elif data in ["back_to_welcome", "back_main"]:
        context.user_data['action'] = None
        await query.message.delete()
        await show_appropriate_menu(update, context, int(user_id))

    # =================================================================
    # 🌙 Night rest mode section (developer and coordinator)
    # =================================================================
    elif data == "night_sleep_mode":
        has_acc = len(user.get('accounts', [])) > 0
        start_h = user.get('night_start')
        end_h = user.get('night_end')
        has_time = (start_h is not None) and (end_h is not None)
        
        status_txt = 'Disabled ❌' if not user.get('night_mode_enabled', False) else 'Active ✅'
        time_txt = f"from {start_h}:00 to {end_h}:00" if has_time else 'Not set'
        
        msg = (
            '🌙 Night mode\\n\\n'
            'You can choose the time to stop posting and the time when posting resumes.\\n\\n'
            f"Section status: {status_txt}\n"
            f"Stop and resume time: {time_txt}"
        )
        
        kb = [
            [InlineKeyboardButton('⏰ Set posting stop time', callback_data="night_set_start", style="success")],
            [InlineKeyboardButton('⏰ Time when posting resumes', callback_data="night_set_end", style="success")],
            [InlineKeyboardButton('✅ Enable' if not user.get('night_mode_enabled') else '❌ Disable', callback_data="night_toggle", style="danger")],
            [InlineKeyboardButton('🔙 Back', callback_data="back_main")]
        ]
        await edit_caption(msg, InlineKeyboardMarkup(kb))

    elif data in ["night_set_start", "night_set_end"]:
        # Security restriction: require an account before setting the time
        if not user.get('accounts'):
            await query.answer("⚠️ You can't set night mode! You must add an account first.", show_alert=True)
            return
            
        target = "start" if data == "night_set_start" else "end"
        title = 'Set posting stop time (hour 0-23):' if target == "start" else 'Set the time when posting resumes (hour 0-23):'
        
        buttons = []
        for h in range(24):
            buttons.append(InlineKeyboardButton(f"{h:02d}:00", callback_data=f"night_save_{target}_{h}"))
        
        kb_grid = [buttons[i:i + 4] for i in range(0, len(buttons), 4)]
        kb_grid.append([InlineKeyboardButton('🔙 Back', callback_data="night_sleep_mode")])
        
        await edit_caption(f"{title}", InlineKeyboardMarkup(kb_grid))

    elif data.startswith("night_save_"):
        parts = data.split("_")
        target = parts[2]
        hour = int(parts[3])
        
        if target == "start": user['night_start'] = hour
        else: user['night_end'] = hour
        
        save_data()
        await query.answer('Schedule saved successfully!', show_alert=False)
        
        # Redirect to night mode list
        has_time = (user.get('night_start') is not None) and (user.get('night_end') is not None)
        status_txt = 'Disabled ❌' if not user.get('night_mode_enabled', False) else 'Active ✅'
        time_txt = f"From {user.get('night_start')}:00 to {user.get('night_end')}:00" if has_time else 'Not set'
        
        msg = (
            '🌙 Night mode\\n\\n'
            'You can choose the time to stop posting and the time when posting resumes.\\n\\n'
            f"Section status: {status_txt}\n"
            f"Pause and resume time: {time_txt}"
        )
        
        kb = [
            [InlineKeyboardButton('⏰ Set posting stop time', callback_data="night_set_start")],
            [InlineKeyboardButton('⏰ Time when posting resumes', callback_data="night_set_end")],
            [InlineKeyboardButton('✅ Enable' if not user.get('night_mode_enabled') else '❌ Disable', callback_data="night_toggle")],
            [InlineKeyboardButton('🔙 Back', callback_data="back_main")]
        ]
        await edit_caption(msg, InlineKeyboardMarkup(kb))

    elif data == "night_toggle":
        # Conditional security restrictions: account + time setting
        if not user.get('accounts'):
            await query.answer('❌ You must add an account first to enable night mode!', show_alert=True)
            return
            
        if user.get('night_start') is None or user.get('night_end') is None:
            await query.answer('❌ Please set the posting stop time and resume time first!', show_alert=True)
            return

        user['night_mode_enabled'] = not user.get('night_mode_enabled', False)
        save_data()
        
        status_msg = 'Night mode activated' if user['night_mode_enabled'] else 'Night mode disabled'
        await query.answer(status_msg, show_alert=True)
        
        has_time = (user.get('night_start') is not None) and (user.get('night_end') is not None)
        status_txt = 'Disabled ❌' if not user.get('night_mode_enabled', False) else 'Active ✅'
        time_txt = f"From {user.get('night_start')}:00 to {user.get('night_end')}:00" if has_time else 'Not set'
        
        msg = (
            '🌙 Night mode\\n\\n'
            'You can choose the time to stop posting and the time when posting resumes.\\n\\n'
            f"Section status: {status_txt}\n"
            f"Pause and resume time: {time_txt}"
        )
        
        kb = [
            [InlineKeyboardButton('⏰ Set posting stop time', callback_data="night_set_start")],
            [InlineKeyboardButton('⏰ Time when posting resumes', callback_data="night_set_end")],
            [InlineKeyboardButton('✅ Enable' if not user.get('night_mode_enabled') else '❌ Disable', callback_data="night_toggle")],
            [InlineKeyboardButton('🔙 Back', callback_data="back_main")]
        ]
        await edit_caption(msg, InlineKeyboardMarkup(kb))

    # =================================================================
    # ⭐️ Section for purchasing star codes for users
    # =================================================================
    elif data == "buy_stars_menu":
        p1 = STAR_PRICES.get("1m", 50)
        p3 = STAR_PRICES.get("3m", 100)
        p6 = STAR_PRICES.get("6m", 150)
        p12 = STAR_PRICES.get("1y", 300)
        
        msg = '⭐ Choose the subscription duration to buy the code with stars:'
        kb = [
            [InlineKeyboardButton(f"📅 1 month - ⭐ {p1}", callback_data="buy_plan_1m")],
            [InlineKeyboardButton(f"📅 3 months - ⭐ {p3}", callback_data="buy_plan_3m")],
            [InlineKeyboardButton(f"📅 6 months - ⭐ {p6}", callback_data="buy_plan_6m")],
            [InlineKeyboardButton(f"📅 Full year - ⭐ {p12}", callback_data="buy_plan_1y")],
            [InlineKeyboardButton('🔙 Back', callback_data="back_to_welcome")]
        ]
        await edit_caption(msg, InlineKeyboardMarkup(kb))

    elif data.startswith("buy_plan_"):
        plan = data.replace("buy_plan_", "")
        plans_info = {
            "1m": ('One-month subscription', STAR_PRICES.get("1m", 50), 30),
            "3m": ('3-month subscription', STAR_PRICES.get("3m", 100), 90),
            "6m": ('6-month subscription', STAR_PRICES.get("6m", 150), 180),
            "1y": ('Full-year subscription', STAR_PRICES.get("1y", 300), 365),
        }
        
        if plan in plans_info:
            title, price, days = plans_info[plan]
            prices = [LabeledPrice(title, price)]
            payload = f"stars_code_{plan}_{days}_{price}_{query.from_user.id}"
            
            await context.bot.send_invoice(
                chat_id=query.from_user.id,
                title=f"Purchase code {title}",
                description=f"Get an automatic activation code for {days} days in stars",
                payload=payload,
                provider_token="", # empty for Telegram Stars
                currency="XTR",
                prices=prices
            )
            await query.answer('A Stars purchase invoice has been sent to you!', show_alert=False)

    # =================================================================
    # 👑 Admin control panel and new options
    # =================================================================
    elif data == "admin_panel" and int(user_id) in ADMINS:
        await edit_caption('Administrative control panel and full control:', get_admin_keyboard())

    elif data == "adm_star_prices_menu" and int(user_id) in ADMINS:
        msg = (
            '⚙️ Manage Stars prices:\\n\\n'
            f"• 1 month: ⭐ {STAR_PRICES.get('1m', 50)}\n"
            f"• 3 months: ⭐ {STAR_PRICES.get('3m', 100)}\n"
            f"• 6 months: ⭐ {STAR_PRICES.get('6m', 150)}\n"
            f"• 1 year: ⭐ {STAR_PRICES.get('1y', 300)}\n\n"
            'Tap the package to edit its price:'
        )
        kb = [
            [InlineKeyboardButton('Edit 1-month price', callback_data="adm_edit_price_1m", style="primary"),
             InlineKeyboardButton('Edit 3-month price', callback_data="adm_edit_price_3m", style="primary")],
            [InlineKeyboardButton('Edit 6-month price', callback_data="adm_edit_price_6m", style="primary"),
             InlineKeyboardButton('Edit 1-year price', callback_data="adm_edit_price_1y", style="primary")],
            [InlineKeyboardButton('🔙 Back', callback_data="admin_panel")]
        ]
        await edit_caption(msg, InlineKeyboardMarkup(kb))

    elif data.startswith("adm_edit_price_") and int(user_id) in ADMINS:
        p_key = data.replace("adm_edit_price_", "")
        context.user_data['target_price_key'] = p_key
        context.user_data['action'] = 'adm_setting_star_price'
        await edit_caption(
            f"Send the new price in stars for the selected package (`{p_key}`):",
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="adm_star_prices_menu", style="danger")]])
        )

    elif data == "adm_view_buyers" and int(user_id) in ADMINS:
        if not CODE_BUYERS:
            await edit_caption(
                'There are no buyers for the Stars code yet.',
                InlineKeyboardMarkup([[InlineKeyboardButton('🔙 Back', callback_data="admin_panel")]])
            )
            return

        kb = []
        for idx, b in enumerate(CODE_BUYERS):
            btn_txt = f"🧑 {b.get('user_id')} | {b.get('plan')} | ⭐ {b.get('stars')}"
            kb.append([
                InlineKeyboardButton(btn_txt, callback_data=f"adm_buyer_info_{idx}"),
                InlineKeyboardButton('🗑️ Delete', callback_data=f"adm_del_buyer_{idx}", style="danger")
            ])
        kb.append([InlineKeyboardButton('🗑️ Clear all records', callback_data="adm_clear_all_buyers", style="danger")])
        kb.append([InlineKeyboardButton('🔙 Back', callback_data="admin_panel")])
        
        await edit_caption(
            f"🛍️ List of code buyers in stars ({len(CODE_BUYERS)}):",
            InlineKeyboardMarkup(kb)
        )

    elif data.startswith("adm_buyer_info_") and int(user_id) in ADMINS:
        idx = int(data.replace("adm_buyer_info_", ""))
        if 0 <= idx < len(CODE_BUYERS):
            b = CODE_BUYERS[idx]
            info = (
                '📑 Purchase details:\\n\\n'
                f"• User: `{b.get('user_id')}`\n"
                f"• Acquired code: `{b.get('code')}`\n"
                f"• Plan: `{b.get('plan')}`\n"
                f"• Paid stars: ⭐ `{b.get('stars')}`\n"
                f"• Date: `{b.get('date')}`"
            )
            await query.answer(format_text(info), show_alert=True)

    elif data.startswith("adm_del_buyer_") and int(user_id) in ADMINS:
        idx = int(data.replace("adm_del_buyer_", ""))
        if 0 <= idx < len(CODE_BUYERS):
            CODE_BUYERS.pop(idx)
            save_data()
            await query.answer('Record deleted successfully', show_alert=True)
            
        if not CODE_BUYERS:
            await edit_caption(
                'There are no buyers for the Stars code yet.',
                InlineKeyboardMarkup([[InlineKeyboardButton('🔙 Back', callback_data="admin_panel")]])
            )
        else:
            kb = []
            for i, b in enumerate(CODE_BUYERS):
                btn_txt = f"🧑 {b.get('user_id')} | {b.get('plan')} | ⭐ {b.get('stars')}"
                kb.append([
                    InlineKeyboardButton(btn_txt, callback_data=f"adm_buyer_info_{i}"),
                    InlineKeyboardButton('🗑️ Delete', callback_data=f"adm_del_buyer_{i}")
                ])
            kb.append([InlineKeyboardButton('🗑️ Clear all records', callback_data="adm_clear_all_buyers")])
            kb.append([InlineKeyboardButton('🔙 Back', callback_data="admin_panel")])
            await edit_caption(
                "🛍️ List of code buyers by stars ({len(CODE_BUYERS)}):",
                InlineKeyboardMarkup(kb)
            )

    elif data == "adm_clear_all_buyers" and int(user_id) in ADMINS:
        CODE_BUYERS.clear()
        save_data()
        await edit_caption(
            'All buyer records cleared successfully.',
            InlineKeyboardMarkup([[InlineKeyboardButton('🔙 Back', callback_data="admin_panel")]])
        )

    elif data == "adm_gen_code" and int(user_id) in ADMINS:
        await edit_caption(
            'Send the code duration in days (example: 30):',
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="admin_panel")]])
        )
        context.user_data['action'] = 'adm_code_days'

    elif data == "adm_code_info" and int(user_id) in ADMINS:
        await edit_caption(
            'Send the subscription code to check its information:',
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="admin_panel")]])
        )
        context.user_data['action'] = 'adm_check_code_info'

    elif data == "adm_add_sub_manual" and int(user_id) in ADMINS:
        await edit_caption(
            'Send the user ID to activate their subscription:',
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="admin_panel")]])
        )
        context.user_data['action'] = 'adm_manual_id'

    elif data == "adm_delete_sub_manual" and int(user_id) in ADMINS:
        await edit_caption(
            'Send the user ID to delete/cancel their subscription manually:',
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="admin_panel")]])
        )
        context.user_data['action'] = 'adm_del_sub_id'

    elif data == "adm_bot_stats" and int(user_id) in ADMINS:
        total_users = len(USERS_DATA)
        active_subs = sum(1 for u in USERS_DATA.values() if is_subscribed(list(USERS_DATA.keys())[list(USERS_DATA.values()).index(u)]))
        total_accs = sum(len(u.get('accounts', [])) for u in USERS_DATA.values())
        total_codes = len(VALID_CODES)
        
        stats_msg = (
            '📈 Administrative bot statistics:\\n\\n'
            f"🧑 Total users: `{total_users}`\n"
            f"✨ Active subscriptions: `{active_subs}`\n"
            f"📲 Total connected accounts: `{total_accs}`\n"
            f"🔐 Available active codes: `{total_codes}`\n"
            f"🛍️ Total star sales: `{len(CODE_BUYERS)}`"
        )
        await edit_caption(
            stats_msg,
            InlineKeyboardMarkup([[InlineKeyboardButton('🔙 Back', callback_data="admin_panel")]])
        )

    elif data == "adm_start_msg_menu" and int(user_id) in ADMINS:
        kb = [
            [InlineKeyboardButton('✏️ Set new text for /start', callback_data="adm_set_start_msg", style="primary")],
            [InlineKeyboardButton('🔄 Restore default text', callback_data="adm_reset_start_msg", style="success")],
            [InlineKeyboardButton('🔙 Back', callback_data="admin_panel")]
        ]
        curr_msg = CUSTOM_START_MSG if CUSTOM_START_MSG else 'Default text'
        await edit_caption(
            f"Settings for /start message:\n\nCurrent text:\n{curr_msg}",
            InlineKeyboardMarkup(kb)
        )

    elif data == "adm_set_start_msg" and int(user_id) in ADMINS:
        info_msg = 'Send the new /start message text now with your preferred formatting:'
        await edit_caption(
            info_msg,
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="adm_start_msg_menu")]])
        )
        context.user_data['action'] = 'adm_waiting_start_text'

    elif data == "adm_reset_start_msg" and int(user_id) in ADMINS:
        CUSTOM_START_MSG = None
        save_data()
        await query.answer('The /start message has been reset to default', show_alert=True)
        await edit_caption(
            'Default text set successfully!',
            get_admin_keyboard()
        )

    elif data == "broadcast" and int(user_id) in ADMINS:
        await edit_caption(
            'Send the broadcast/message to be sent to all users:',
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="admin_panel")]])
        )
        context.user_data['action'] = 'adm_broadcast'

    elif data == "adm_force_sub_menu" and int(user_id) in ADMINS:
        await edit_caption(
            'Mandatory subscription management:',
            get_admin_sub_menu()
        )

    elif data == "ch_add" and int(user_id) in ADMINS:
        await edit_caption(
            'Send the channel username now (example: @uut4u):',
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="adm_force_sub_menu")]])
        )
        context.user_data['action'] = 'adm_add_ch'

    elif data == "ch_view" and int(user_id) in ADMINS:
        chs = "\n".join(REQUIRED_CHANNELS) if REQUIRED_CHANNELS else 'No channels added'
        await edit_caption(
            f"Mandatory subscription channels:\n\n{chs}",
            get_admin_sub_menu()
        )

    elif data == "ch_del" and int(user_id) in ADMINS:
        if not REQUIRED_CHANNELS:
            await edit_caption(
                'There are no channels to delete.',
                get_admin_sub_menu()
            )
            return
        kb = [[InlineKeyboardButton(f"🗑️ Delete {ch}", callback_data=f"del_ch_{ch}")] for ch in REQUIRED_CHANNELS]
        kb.append([InlineKeyboardButton('🔙 Back', callback_data="adm_force_sub_menu")])
        await edit_caption(
            'Choose the channel you want to delete:',
            InlineKeyboardMarkup(kb)
        )

    elif data.startswith("del_ch_") and int(user_id) in ADMINS:
        target_ch = data.replace("del_ch_", "")
        if target_ch in REQUIRED_CHANNELS:
            REQUIRED_CHANNELS.remove(target_ch)
            save_data()
            await query.answer('Channel deleted successfully', show_alert=True)
        await edit_caption(
            'Mandatory subscription management:',
            get_admin_sub_menu()
        )

    elif data == "adm_admins_menu" and int(user_id) in ADMINS:
        await edit_caption(
            'Admins control section:',
            get_admin_manage_menu()
        )

    elif data == "admin_add" and int(user_id) in ADMINS:
        await edit_caption(
            'Send the ID of the person to promote to admin:',
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="adm_admins_menu")]])
        )
        context.user_data['action'] = 'adm_add_admin_id'

    elif data == "admin_view" and int(user_id) in ADMINS:
        admins_str = "\n".join([f"• `{a}`" for a in ADMINS])
        await edit_caption(
            f"Admin list:\n\n{admins_str}",
            get_admin_manage_menu()
        )

    elif data == "admin_del" and int(user_id) in ADMINS:
        kb = [[InlineKeyboardButton(f"🗑️ Delete {a}", callback_data=f"del_adm_{a}")] for a in ADMINS if a != OWNER_ID]
        kb.append([InlineKeyboardButton('🔙 Back', callback_data="adm_admins_menu")])
        await edit_caption(
            'Choose the admin to delete:',
            InlineKeyboardMarkup(kb)
        )

    elif data.startswith("del_adm_") and int(user_id) in ADMINS:
        target_a = int(data.replace("del_adm_", ""))
        if target_a in ADMINS and target_a != OWNER_ID:
            ADMINS.remove(target_a)
            save_data()
            await query.answer('Admin deleted successfully', show_alert=True)
        await edit_caption(
            'Admins control section:',
            get_admin_manage_menu()
        )

    elif data == "adm_edit_rights" and int(user_id) in ADMINS:
        msg = f"Edit permissions:\n\nCurrent developer user: {DEVELOPER_USER}\nCurrent source channel: {SOURCE_CHANNEL}\n\nSend the new permissions:\n`@developer @channel`"
        await edit_caption(
            msg,
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="admin_panel")]])
        )
        context.user_data['action'] = 'adm_set_rights'

    elif data == "adm_ready_groups_menu" and int(user_id) in ADMINS:
        await edit_caption(
            'Ready groups control panel:',
            get_admin_ready_groups_menu()
        )

    elif data == "adm_add_ready_group" and int(user_id) in ADMINS:
        kb = [
            [InlineKeyboardButton('🔥 Supergroups', callback_data="adm_sel_cat_super")],
            [InlineKeyboardButton('🔄 Exchange groups', callback_data="adm_sel_cat_exchange")],
            [InlineKeyboardButton('📁 Other groups', callback_data="adm_sel_cat_other")],
            [InlineKeyboardButton('❌ Cancel', callback_data="adm_ready_groups_menu")]
        ]
        await edit_caption(
            'Choose the section to add a group to:',
            InlineKeyboardMarkup(kb)
        )

    elif data.startswith("adm_sel_cat_") and int(user_id) in ADMINS:
        cat = data.replace("adm_sel_cat_", "")
        context.user_data['temp_ready_cat'] = cat
        await edit_caption(
            'Send the group name and link separated by a hyphen (-) example:\\n`Developers group - https://t.me/example`',
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="adm_ready_groups_menu")]])
        )
        context.user_data['action'] = 'adm_adding_ready_group'

    elif data == "adm_view_ready_groups" and int(user_id) in ADMINS:
        kb = []
        for cat_key, cat_name in [("super", 'Super groups'), ("exchange", 'Exchange groups'), ("other", 'Other groups')]:
            for idx, g in enumerate(READY_GROUPS.get(cat_key, [])):
                kb.append([
                    InlineKeyboardButton(f"{g['title']} ({cat_name})", callback_data="none"),
                    InlineKeyboardButton('🗑️ Delete', callback_data=f"adm_del_rg_{cat_key}_{idx}")
                ])
        kb.append([InlineKeyboardButton('🔙 Back', callback_data="adm_ready_groups_menu")])
        if len(kb) == 1:
            await edit_caption(
                'No ready groups added currently.',
                get_admin_ready_groups_menu()
            )
        else:
            await edit_caption(
                'Choose the ready group to delete:',
                InlineKeyboardMarkup(kb)
            )

    elif data.startswith("adm_del_rg_") and int(user_id) in ADMINS:
        parts = data.split("_")
        cat_key = parts[3]
        idx = int(parts[4])
        if cat_key in READY_GROUPS and 0 <= idx < len(READY_GROUPS[cat_key]):
            removed = READY_GROUPS[cat_key].pop(idx)
            save_data()
            await query.answer(f"Deleted {removed['title']}", show_alert=True)
        await edit_caption(
            'Ready groups control panel:',
            get_admin_ready_groups_menu()
        )

    # =================================================================
    # 👥 Ready groups section for users
    # =================================================================
    elif data == "ready_groups_menu":
        await edit_caption(
            'Ready groups section:\\n\\nChoose the type of groups you want to join:',
            get_ready_groups_main_keyboard()
        )

    elif data.startswith("view_ready_cat_"):
        cat_key = data.replace("view_ready_cat_", "")
        cat_names = {"super": 'Super groups', "exchange": 'Exchange groups', "other": 'Other groups'}
        groups_list = READY_GROUPS.get(cat_key, [])

        if not groups_list:
            await edit_caption(
                f"There are no groups currently added in the section ({cat_names.get(cat_key, '')}).",
                get_ready_groups_main_keyboard()
            )
            return

        kb = []
        for idx, g in enumerate(groups_list):
            kb.append([InlineKeyboardButton(f"📁 {g['title']}", callback_data=f"join_rg_{cat_key}_{idx}")])
        kb.append([InlineKeyboardButton('🔙 Back', callback_data="ready_groups_menu")])

        await edit_caption(
            f"Section {cat_names.get(cat_key, '')}:\n\nPress any group to join it with your accounts and add it for publishing:",
            InlineKeyboardMarkup(kb)
        )

    elif data.startswith("join_rg_"):
        parts = data.split("_")
        cat_key = parts[2]
        idx = int(parts[3])
        group_item = READY_GROUPS.get(cat_key, [])[idx] if cat_key in READY_GROUPS and idx < len(READY_GROUPS[cat_key]) else None

        if not group_item:
            await query.answer('Group does not exist', show_alert=True)
            return

        link = group_item['link']

        if not user.get('accounts'):
            await query.answer('Please add accounts first to join the group!', show_alert=True)
            return

        await query.answer('Your accounts are joining the group... please wait', show_alert=False)

        success_accs = 0
        for acc in user.get('accounts', []):
            phone = str(acc['phone'])
            client = ACTIVE_CLIENTS.get(phone)
            if not client or not client.is_connected:
                session_path = os.path.join(SESSION_DIR, phone)
                client = Client(name=session_path, api_id=API_ID, api_hash=API_HASH)
                try:
                    await client.start()
                    register_session_reply_handler(client, user_id)
                    ACTIVE_CLIENTS[phone] = client
                except Exception:
                    continue

            try:
                chat_obj = await client.join_chat(link)
                target_val = f"@{chat_obj.username}" if chat_obj.username else str(chat_obj.id)
                if target_val not in user['groups']:
                    user['groups'].append(target_val)
                success_accs += 1
            except Exception:
                try:
                    target_val = link
                    if "t.me/" in target_val and not ("t.me/+" in target_val or "t.me/joinchat/" in target_val):
                        target_val = "@" + target_val.split("t.me/")[1].replace("/", "")
                    if target_val not in user['groups']:
                        user['groups'].append(target_val)
                    success_accs += 1
                except Exception:
                    pass

        save_data()
        await edit_caption(
            f"Your accounts ({success_accs}) successfully joined the group ({group_item['title']}) and it was added to the publishing list!",
            get_ready_groups_main_keyboard()
        )

    # =================================================================
    # Remaining sections for auto-management and messages
    # =================================================================
    elif data == "auto_reply_pm_menu":
        asyncio.create_task(start_user_clients(user_id))
        pm_status = 'Enabled' if user.get('pm_auto_reply_enabled', False) else 'Disabled'
        pm_text = user.get('pm_reply_text', 'The account owner is currently busy, leave your message and you will be replied to as soon as they are free.')
        msg = f"📌 Private auto-reply section (for users):\n\n📊 Status: {pm_status}\n📝 Current reply template:\n`{pm_text}`"
        await edit_caption(msg, get_pm_reply_keyboard(user_id))

    elif data == "enable_pm_reply":
        user['pm_auto_reply_enabled'] = True
        save_data()
        asyncio.create_task(start_user_clients(user_id))
        await query.answer('Private auto-reply enabled', show_alert=True)
        pm_status = 'Enabled'
        pm_text = user.get('pm_reply_text', 'The account owner is currently busy, leave your message and you will be replied to as soon as they are free.')
        msg = f"📌 Private auto-reply section (for users):\n\n📊 Status: {pm_status}\n📝 Current reply template:\n`{pm_text}`"
        await edit_caption(msg, get_pm_reply_keyboard(user_id))

    elif data == "disable_pm_reply":
        user['pm_auto_reply_enabled'] = False
        save_data()
        asyncio.create_task(start_user_clients(user_id))
        await query.answer('Private auto-reply disabled', show_alert=True)
        pm_status = 'Disabled'
        pm_text = user.get('pm_reply_text', 'The account owner is currently busy, leave your message and you will be replied to as soon as they are free.')
        msg = f"📌 Private auto-reply section (for users):\n\n📊 Status: {pm_status}\n📝 Current reply template:\n`{pm_text}`"
        await edit_caption(msg, get_pm_reply_keyboard(user_id))

    elif data == "edit_pm_reply_text":
        await edit_caption(
            'Send the new private auto-reply template:',
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="auto_reply_pm_menu")]])
        )
        context.user_data['action'] = 'editing_pm_reply_text'

    elif data == "user_pm_broadcast":
        if not user.get('accounts'):
            await edit_caption(
                'Please add accounts first to broadcast in private!',
                get_pm_reply_keyboard(user_id)
            )
            return
        await edit_caption(
            'Send the broadcast text you want to send to all private chats of your linked accounts:',
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="auto_reply_pm_menu")]])
        )
        context.user_data['action'] = 'entering_user_pm_broadcast'

    elif data == "auto_reply_group_menu":
        asyncio.create_task(start_user_clients(user_id))
        replies = user.get('auto_replies', {})
        msg = f"📌 Auto-replies section in groups:\n\nNumber of replies added to groups: `{len(replies)}`"
        kb = [
            [InlineKeyboardButton('➕ Add a group reply', callback_data="add_auto_reply", style="success")],
            [InlineKeyboardButton('📋 View or delete group replies', callback_data="view_auto_replies", style="danger")],
            [InlineKeyboardButton('🔙 Back to main menu', callback_data="back_main")]
        ]
        await edit_caption(msg, InlineKeyboardMarkup(kb))

    elif data == "add_auto_reply":
        await edit_caption(
            'Send the trigger keyword for the auto-reply in groups:',
            InlineKeyboardMarkup([[InlineKeyboardButton('❌ Cancel', callback_data="auto_reply_group_menu")]])
        )
        context.user_data['action'] = 'adding_reply_key'

    elif data.startswith("select_reply_text_"):
        selected_target = data.replace("select_reply_text_", "")
        reply_key = context.user_data.get('temp_reply_key')
        reply_text = context.user_data.get('temp_reply_text')
        
        if reply_key and reply_text:
            if 'auto_replies' not in user: user['auto_replies'] = {}
            user['auto_replies'][reply_key] = {"reply": reply_text, "text_index": selected_target}
            save_data()
            asyncio.create_task(start_user_clients(user_id))
            
            target_str = 'All templates' if selected_target == "all" else f"template number [{int(selected_target)+1}]"
            await edit_caption(
                f"Reply added successfully!\n\nKeyword: `{reply_key}`\nText: {reply_text}\nAssigned to template: {target_str}",
                get_main_keyboard(int(user_id))
            )
        context.user_data['action'] = None

    elif data == "view_auto_replies":
        replies = user.get('auto_replies', {})
        if not replies:
            await edit_caption(
                'No auto-replies have been added for groups yet.',
                get_main_keyboard(int(user_id))
            )
            return
            
        kb = []
        for key, val in replies.items():
            t_idx = val.get('text_index', 'all')
            txt_info = 'All' if t_idx == 'all' else f"Template {int(t_idx)+1}"
            kb.append([
                InlineKeyboardButton(f"💬 {key} ({txt_info})", callback_data="none"),
                InlineKeyboardButton('🗑️ Delete', callback_data=f"del_reply_{key}")
            ])
        kb.append([InlineKeyboardButton('🔙 Back', callback_data="auto_reply_group_menu")])
        await edit_caption('List of added group replies:', InlineKeyboardMarkup(kb))

    elif data.startswith("del_reply_"):
        key_to_del = data.replace("del_reply_", "")
        if key_to_del in user.get('auto_replies', {}):
            del user['auto_replies'][key_to_del]
            save_data()
            await query.answer(f"Reply for ({key_to_del}) has been deleted", show_alert=True)
            
        replies = user.get('auto_replies', {})
        if not replies:
            await edit_caption(
                'No auto-replies have been added for groups yet.',
                get_main_keyboard(int(user_id))
            )
        else:
            kb = []
            for key, val in replies.items():
                t_idx = val.get('text_index', 'all')
                txt_info = 'All' if t_idx == 'all' else f"Template {int(t_idx)+1}"
                kb.append([
                    InlineKeyboardButton(f"💬 {key} ({txt_info})", callback_data="none"),
                    InlineKeyboardButton('🗑️ Delete', callback_data=f"del_reply_{key}")
                ])
            kb.append([InlineKeyboardButton('🔙 Back', callback_data="auto_reply_group_menu")])
            await edit_caption('List of added group replies:', InlineKeyboardMarkup(kb))

    elif data == "manage_texts_menu":
        texts_count = len(user.get('texts', []))
        msg = f"📌 Multi-template management section:\n\nNumber of templates currently added: `{texts_count}`"
        await edit_caption(msg, get_texts_keyboard())

    elif data == "add_text":
        await edit_caption(
            'Send the new auto-post template:',
            InlineKeyboardMarkup([[InlineKeyboardButton('🔙 Back', callback_data="manage_texts_menu")]])
        )
        context.user_data['action'] = 'adding_text'

    elif data == "view_texts":
        texts = user.get('texts', [])
        if not texts:
            await edit_caption(
                'No templates have been added yet.',
                get_texts_keyboard()
            )
            return
        kb = []
        for idx, txt in enumerate(texts):
            short_txt = txt[:25] + "..." if len(txt) > 25 else txt
            kb.append([
                InlineKeyboardButton(f"[{idx+1}]: {short_txt}", callback_data="none"),
                InlineKeyboardButton('🗑️ Delete', callback_data=f"del_text_{idx}")
            ])
        kb.append([InlineKeyboardButton('🔙 Back', callback_data="manage_texts_menu")])
        await edit_caption(
            f"List of templates added to the system ({len(texts)}):",
            InlineKeyboardMarkup(kb)
        )

    elif data.startswith("del_text_"):
        idx = int(data.replace("del_text_", ""))
        texts = user.get('texts', [])
        if 0 <= idx < len(texts):
            texts.pop(idx)
            save_data()
            await query.answer('Template deleted successfully', show_alert=True)

        if not user.get('texts', []):
            await edit_caption(
                'No templates have been added yet.',
                get_texts_keyboard()
            )
        else:
            kb = []
            for i, txt in enumerate(user['texts']):
                short_txt = txt[:25] + "..." if len(txt) > 25 else txt
                kb.append([
                    InlineKeyboardButton(f"[{i+1}]: {short_txt}", callback_data="none"),
                    InlineKeyboardButton('🗑️ Delete', callback_data=f"del_text_{i}")
                ])
            kb.append([InlineKeyboardButton('🔙 Back', callback_data="manage_texts_menu")])
            await edit_caption(
                f"List of templates added to the system ({len(user['texts'])}):",
                InlineKeyboardMarkup(kb)
            )

    elif data == "clear_all_texts":
        user['texts'] = []
        save_data()
        await edit_caption(
            'All templates deleted successfully.',
            get_texts_keyboard()
        )

    elif data == "manage_groups_menu":
        groups_count = len(user.get('groups', []))
        msg = f"📌 Groups management section:\n\nNumber of groups added for posting: `{groups_count}`"
        await edit_caption(msg, get_groups_keyboard())

    elif data == "view_groups":
        groups = user.get('groups', [])
        if not groups:
            await edit_caption(
                'No groups have been added.',
                get_groups_keyboard()
            )
            return

        kb = []
        for idx, grp in enumerate(groups):
            kb.append([
                InlineKeyboardButton(f"{grp}", callback_data="none"),
                InlineKeyboardButton('🗑️ Delete', callback_data=f"del_single_grp_{idx}")
            ])
        kb.append([InlineKeyboardButton('🔙 Back', callback_data="manage_groups_menu")])
        await edit_caption(
            f"Groups currently added for posting ({len(groups)}):",
            InlineKeyboardMarkup(kb)
        )

    elif data.startswith("del_single_grp_"):
        idx = int(data.replace("del_single_grp_", ""))
        groups = user.get('groups', [])
        if 0 <= idx < len(groups):
            groups.pop(idx)
            save_data()
            await query.answer('Group removed from the broadcast list', show_alert=True)

        if not user.get('groups', []):
            await edit_caption(
                'No groups have been added.',
                get_groups_keyboard()
            )
        else:
            kb = []
            for i, grp in enumerate(user['groups']):
                kb.append([
                    InlineKeyboardButton(f"{grp}", callback_data="none"),
                    InlineKeyboardButton('🗑️ Delete', callback_data=f"del_single_grp_{i}")
                ])
            kb.append([InlineKeyboardButton('🔙 Back', callback_data="manage_groups_menu")])
            await edit_caption(
                f"Groups currently added for posting ({len(user['groups'])}):",
                InlineKeyboardMarkup(kb)
            )

    elif data == "clear_all_groups":
        user['groups'] = []
        save_data()
        await edit_caption(
            'All groups cleared successfully.',
            get_groups_keyboard()
        )

    elif data == "manage_accs":
        kb = [
            [InlineKeyboardButton('➕ Add a new account', callback_data="acc_add", style="success")],
            [InlineKeyboardButton('📋 View added accounts', callback_data="acc_view", style="primary")],
            [InlineKeyboardButton('🗑️ Delete all accounts', callback_data="acc_del", style="danger")],
            [InlineKeyboardButton('🔙 Back', callback_data="back_main")]
        ]
        status = 'No accounts added.' if not user['accounts'] else f"You have ({len(user['accounts'])}) accounts added."
        await edit_caption(
            f"{status}\n\nChoose an action:",
            InlineKeyboardMarkup(kb)
        )
    
    elif data == "acc_view":
        if not user['accounts']:
            msg = 'No accounts added currently.'
        else:
            acc_list = "\n".join([f"• `{acc['phone']}`" for acc in user['accounts']])
            msg = f"List of added accounts ({len(user['accounts'])}):\n\n{acc_list}"
        kb = [[InlineKeyboardButton('🔙 Back', callback_data="manage_accs")]]
        await edit_caption(msg, InlineKeyboardMarkup(kb))

    elif data == "acc_add":
        await edit_caption(
            'Step [1/3]: Please send the phone number with country code (example: +9647xxxxxxx) or press Back:',
            InlineKeyboardMarkup([[InlineKeyboardButton('🔙 Back', callback_data="manage_accs")]])
        )
        context.user_data['action'] = 'pyro_phone'
    
    elif data == "acc_del":
        for acc in user.get('accounts', []):
            p = str(acc['phone'])
            if p in ACTIVE_CLIENTS:
                try: asyncio.create_task(ACTIVE_CLIENTS[p].stop())
                except: pass
                ACTIVE_CLIENTS.pop(p, None)
        user['accounts'] = []
        save_data()
        await edit_caption(
            'All your accounts have been successfully deleted.',
            get_main_keyboard(int(user_id))
        )

    elif data == "start_post":
        if not user['accounts']:
            await edit_caption(
                'You cannot start posting. Please add an account first.',
                get_main_keyboard(int(user_id))
            )
            return
        if not user.get('interval') or user['interval'] <= 0:
            await edit_caption(
                'You cannot start posting. Please set the posting time first.',
                get_main_keyboard(int(user_id))
            )
            return
        if not user['groups']:
            await edit_caption(
                'You cannot start posting. Please add/select at least one group first.',
                get_main_keyboard(int(user_id))
            )
            return
        if not user.get('texts'):
            await edit_caption(
                'You cannot start posting. Please add at least one template.',
                get_main_keyboard(int(user_id))
            )
            return
            
        if not user.get('is_running', False):
            user['is_running'] = True
            save_data()
            asyncio.create_task(posting_worker(user_id, context))
            await edit_caption(
                f"Automatic posting started successfully!\nInterval between posts: {user['interval']} seconds\nNumber of groups added: {len(user['groups'])}\nNumber of templates used: {len(user['texts'])}",
                get_main_keyboard(int(user_id))
            )
    
    elif data == "stop_post":
        user['is_running'] = False
        save_data()
        await edit_caption(
            'Auto-posting has been stopped.',
            get_main_keyboard(int(user_id))
        )

    elif data == "edit_time":
        await edit_caption(
            f"Current posting interval: ({user.get('interval', 30)}) seconds.\n\nSend the new time in seconds between each post:",
            InlineKeyboardMarkup([[InlineKeyboardButton('🔙 Back', callback_data="back_main")]])
        )
        context.user_data['action'] = 'editing_time'

    elif data == "add_group_manual":
        msg_text = 'Add a group manually for posting:\\n\\n• Send the group username, the public group link, or the invite link (`https://t.me/+...`).'
        await edit_caption(
            msg_text,
            InlineKeyboardMarkup([[InlineKeyboardButton('🔙 Back', callback_data="manage_groups_menu")]])
        )
        context.user_data['action'] = 'adding_group'

    elif data.startswith("list_account_groups_"):
        page = int(data.split("_")[-1])
        if not user['accounts']:
            await edit_caption(
                'No accounts added to extract groups from!',
                get_main_keyboard(int(user_id))
            )
            return

        if 'all_fetched_groups' not in context.user_data or page == 0:
            await edit_caption(
                'Fetching all current real groups for the account... please wait a moment',
                get_main_keyboard(int(user_id))
            )

            acc = user['accounts'][0]
            phone = str(acc['phone'])
            client = ACTIVE_CLIENTS.get(phone)
            
            close_after = False
            if not client or not client.is_connected:
                session_path = os.path.join(SESSION_DIR, phone)
                client = Client(name=session_path, api_id=API_ID, api_hash=API_HASH)
                await client.start()
                close_after = True

            fetched_groups = []
            try:
                async for dialog in client.get_dialogs():
                    chat_type = str(dialog.chat.type).lower()
                    if "group" in chat_type or "supergroup" in chat_type:
                        target_val = f"@{dialog.chat.username}" if dialog.chat.username else str(dialog.chat.id)
                        fetched_groups.append({"id": target_val, "title": dialog.chat.title})
                if close_after:
                    register_session_reply_handler(client, str(user_id))
                    ACTIVE_CLIENTS[phone] = client
            except Exception as e:
                await edit_caption(
                    f"An error occurred while fetching groups: `{e}`",
                    get_main_keyboard(int(user_id))
                )
                return

            context.user_data['all_fetched_groups'] = fetched_groups

        all_fetched = context.user_data.get('all_fetched_groups', [])
        if not all_fetched:
            await edit_caption(
                'No groups found for this account to join.',
                get_main_keyboard(int(user_id))
            )
            return

        per_page = 5
        start_idx = page * per_page
        end_idx = start_idx + per_page
        current_page_groups = all_fetched[start_idx:end_idx]

        kb = []
        for grp in current_page_groups:
            is_added = 'Selected: ' if grp['id'] in user['groups'] else ""
            btn_text = f"📂 {is_added}{grp['title']}"
            kb.append([InlineKeyboardButton(btn_text, callback_data=f"toggle_grp_{grp['id']}_{page}")])

        nav_buttons = []
        if page > 0: nav_buttons.append(InlineKeyboardButton('⬅️ Previous', callback_data=f"list_account_groups_{page-1}", style="danger"))
        if end_idx < len(all_fetched): nav_buttons.append(InlineKeyboardButton('➡️ Next', callback_data=f"list_account_groups_{page+1}", style="success"))

        if nav_buttons: kb.append(nav_buttons)
        kb.append([InlineKeyboardButton('📥 Insert all', callback_data="add_all_fetched_groups", style="primary")])
        kb.append([InlineKeyboardButton('🔙 Back', callback_data="manage_groups_menu")])

        await edit_caption(
            f"Choose groups to select for posting ({len(all_fetched)} groups):",
            InlineKeyboardMarkup(kb)
        )

    elif data.startswith("toggle_grp_"):
        parts = data.split("_")
        page = parts[-1]
        target_gid = "_".join(parts[2:-1])
        
        if target_gid in user['groups']:
            user['groups'].remove(target_gid)
            await query.answer('Group removed from the broadcast list', show_alert=False)
        else:
            user['groups'].append(target_gid)
            await query.answer('Group added to the posting list', show_alert=False)
        save_data()

        all_fetched = context.user_data.get('all_fetched_groups', [])
        page = int(page)
        per_page = 5
        start_idx = page * per_page
        end_idx = start_idx + per_page
        current_page_groups = all_fetched[start_idx:end_idx]

        kb = []
        for grp in current_page_groups:
            is_added = 'Selected: ' if grp['id'] in user['groups'] else ""
            btn_text = f"📂 {is_added}{grp['title']}"
            kb.append([InlineKeyboardButton(btn_text, callback_data=f"toggle_grp_{grp['id']}_{page}")])

        nav_buttons = []
        if page > 0: nav_buttons.append(InlineKeyboardButton('⬅️ Previous', callback_data=f"list_account_groups_{page-1}"))
        if end_idx < len(all_fetched): nav_buttons.append(InlineKeyboardButton('➡️ Next', callback_data=f"list_account_groups_{page+1}"))

        if nav_buttons: kb.append(nav_buttons)
        kb.append([InlineKeyboardButton('📥 Insert all', callback_data="add_all_fetched_groups")])
        kb.append([InlineKeyboardButton('🔙 Back', callback_data="manage_groups_menu")])

        await query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup(kb))

    elif data == "add_all_fetched_groups":
        all_fetched = context.user_data.get('all_fetched_groups', [])
        added_count = 0
        for grp in all_fetched:
            if grp['id'] not in user['groups']:
                user['groups'].append(grp['id'])
                added_count += 1
        save_data()
        await edit_caption(
            f"All groups ({added_count}) have been successfully added to the posting list!",
            get_main_keyboard(int(user_id))
        )

    elif data == "sub_info":
        exp = user['sub_expire']
        if isinstance(exp, str): exp = datetime.fromisoformat(exp)
        await edit_caption(
            f"Your subscription expires on: `{exp.strftime('%Y-%m-%d %H:%M:%S')}`",
            get_main_keyboard(int(user_id))
        )

    elif data == "stats":
        groups_count = len(user['groups'])
        acc_count = len(user['accounts'])
        texts_count = len(user.get('texts', []))
        time_sec = user.get('interval', 30)
        status = 'Running' if user.get('is_running', False) else 'Stopped'
        await edit_caption(
            f"📊 Your current account statistics:\n\n• Posting status: {status}\n• Linked accounts: {acc_count}\n• Groups added: {groups_count}\n• Active templates: {texts_count}\n• Posting interval: {time_sec} seconds",
            get_main_keyboard(int(user_id))
        )

# =================================================================
# ⭐️ Processing star purchases and automatic payment confirmation
# =================================================================
async def precheckout_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.pre_checkout_query
    await query.answer(ok=True)

async def successful_payment_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    payment = update.message.successful_payment
    payload_parts = payment.invoice_payload.split("_")
    
    plan = payload_parts[2]
    days = int(payload_parts[3])
    stars_paid = int(payload_parts[4])
    buyer_user_id = str(update.effective_user.id)
    
    generated_code = "STAR-" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
    VALID_CODES[generated_code] = days
    
    buyer_record = {
        "user_id": buyer_user_id,
        "code": generated_code,
        "plan": plan,
        "stars": stars_paid,
        "date": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    CODE_BUYERS.append(buyer_record)
    save_data()

    success_msg = (
        '🎉 Purchase successful with stars!\\n\\n'
        f"• Your code: `{generated_code}`\n"
        f"• Duration: `{days}` day\n\n"
        'Click the code to copy, then press 📋 Use code to activate the subscription and send it to activate the bot immediately!'
    )
    await send_photo_message(update.effective_chat.id, success_msg, "HTML", get_welcome_keyboard(), context=context)
    
    # Admin notification
    admin_alert = f"⭐️ New star purchase:\n\n👤 User: `{buyer_user_id}`\n🔑 Code: `{generated_code}`\n💰 Stars: {stars_paid}"
    for adm in ADMINS:
        try: await context.bot.send_message(chat_id=adm, text=admin_alert, parse_mode="HTML")
        except: pass

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global DEVELOPER_USER, SOURCE_CHANNEL, CUSTOM_START_MSG
    user_id = str(update.effective_user.id)
    text = update.message.text.strip() if update.message.text else ""
    action = context.user_data.get('action')
    
    if user_id not in USERS_DATA: return
    user = USERS_DATA[user_id]

    if action == 'adm_setting_star_price' and int(user_id) in ADMINS:
        p_key = context.user_data.get('target_price_key')
        try:
            val = int(text)
            STAR_PRICES[p_key] = val
            save_data()
            await send_photo_message(update.effective_chat.id, f"✅ Package price updated (`{p_key}`) to ⭐ {val} stars successfully.", "HTML", get_admin_keyboard(), context=context)
        except:
            await send_photo_message(update.effective_chat.id, '❌ Please enter a valid number.', "HTML", reply_markup=None, context=context)
        context.user_data['action'] = None
        return

    if action == 'entering_code':
        if text in VALID_CODES:
            days = VALID_CODES.pop(text)
            user['sub_expire'] = datetime.now() + timedelta(days=days)
            save_data()
            await send_photo_message(update.effective_chat.id, f"Subscription activated successfully for {days} days!", "HTML", get_main_keyboard(int(user_id)), context=context)
        else:
            await send_photo_message(update.effective_chat.id, 'The code is incorrect or already used!', "HTML", reply_markup=None, context=context)
        context.user_data['action'] = None
        return

    elif action == 'adm_check_code_info' and int(user_id) in ADMINS:
        if text in VALID_CODES:
            days = VALID_CODES[text]
            await send_photo_message(update.effective_chat.id, f"ℹ️ Code details:\n\n• Code: `{text}`\n• Validity: `{days}` days\n• Status: Active and unused.", "HTML", get_admin_keyboard(), context=context)
        else:
            await send_photo_message(update.effective_chat.id, '❌ This code does not exist or has already been used.', "HTML", get_admin_keyboard(), context=context)
        context.user_data['action'] = None
        return

    elif action == 'adm_del_sub_id' and int(user_id) in ADMINS:
        target_id = text
        if target_id in USERS_DATA:
            USERS_DATA[target_id]['sub_expire'] = datetime.now() - timedelta(days=1)
            save_data()
            await send_photo_message(update.effective_chat.id, f"✅ Successfully cleared subscription for user `{target_id}`.", "HTML", get_admin_keyboard(), context=context)
        else:
            await send_photo_message(update.effective_chat.id, '❌ The user does not exist in the database.', "HTML", get_admin_keyboard(), context=context)
        context.user_data['action'] = None
        return

    elif action == 'adm_waiting_start_text' and int(user_id) in ADMINS:
        CUSTOM_START_MSG = update.message.text_html
        save_data()
        await send_photo_message(update.effective_chat.id, '✅ /start message updated successfully!', "HTML", get_admin_keyboard(), context=context)
        context.user_data['action'] = None
        return

    elif action == 'adm_adding_ready_group' and int(user_id) in ADMINS:
        cat = context.user_data.get('temp_ready_cat')
        if "-" in text and cat in READY_GROUPS:
            parts = text.split("-", 1)
            title = parts[0].strip()
            link = parts[1].strip()
            READY_GROUPS[cat].append({"title": title, "link": link})
            save_data()
            await send_photo_message(update.effective_chat.id, f"Group added successfully to section ({cat})!", "HTML", get_admin_ready_groups_menu(), context=context)
        else:
            await send_photo_message(update.effective_chat.id, 'Invalid input format, please separate with a hyphen (-):\n`name - link`', "HTML", reply_markup=None, context=context)
        context.user_data['action'] = None
        return

    elif action == 'adm_code_days' and int(user_id) in ADMINS:
        try:
            days = int(text)
            code = "SUB-" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            VALID_CODES[code] = days
            save_data()
            await send_photo_message(update.effective_chat.id, f"Code created successfully:\n\n`{code}`\n\nDuration: {days} days.", "HTML", get_admin_keyboard(), context=context)
        except:
            await send_photo_message(update.effective_chat.id, 'Please enter a valid number of days.', "HTML", reply_markup=None, context=context)
        context.user_data['action'] = None
        return

    elif action == 'adm_manual_id' and int(user_id) in ADMINS:
        context.user_data['target_sub_id'] = text
        context.user_data['action'] = 'adm_manual_days'
        await send_photo_message(update.effective_chat.id, 'Send the number of subscription days:', "HTML", reply_markup=None, context=context)
        return

    elif action == 'adm_manual_days' and int(user_id) in ADMINS:
        target_id = context.user_data.get('target_sub_id')
        try:
            days = int(text)
            if target_id not in USERS_DATA:
                USERS_DATA[target_id] = {
                    'lang': 'en', 'sub_expire': datetime.now(),
                    'accounts': [], 'groups': [], 'texts': [], 'interval': 30,
                    'is_running': False, 'auto_replies': {},
                    'pm_reply_text': 'The account owner is currently busy, leave your message and you will be replied to as soon as they are free.',
                    'pm_auto_reply_enabled': False,
                    'night_mode_enabled': False,
                    'night_start': None,
                    'night_end': None
                }
            USERS_DATA[target_id]['sub_expire'] = datetime.now() + timedelta(days=days)
            save_data()
            await send_photo_message(update.effective_chat.id, f"Subscription activated for user `{target_id}` for {days} days.", "HTML", get_admin_keyboard(), context=context)
        except:
            await send_photo_message(update.effective_chat.id, 'There was an error in the entered data.', "HTML", reply_markup=None, context=context)
        context.user_data['action'] = None
        return

    elif action == 'adm_broadcast' and int(user_id) in ADMINS:
        success, failed = 0, 0
        for uid in list(USERS_DATA.keys()):
            res = await safe_send_message(context, int(uid), text)
            if res: success += 1
            else: failed += 1
        await send_photo_message(update.effective_chat.id, f"Broadcast completed successfully!\n\nSuccessful: {success}\nFailed: {failed}", "HTML", get_admin_keyboard(), context=context)
        context.user_data['action'] = None
        return

    elif action == 'adm_add_ch' and int(user_id) in ADMINS:
        ch = text.strip()
        if not ch.startswith("@"): ch = "@" + ch
        if ch not in REQUIRED_CHANNELS:
            REQUIRED_CHANNELS.append(ch)
            save_data()
            await send_photo_message(update.effective_chat.id, f"Channel {ch} added successfully!", "HTML", get_admin_sub_menu(), context=context)
        else:
            await send_photo_message(update.effective_chat.id, 'Channel is already added.', "HTML", get_admin_sub_menu(), context=context)
        context.user_data['action'] = None
        return

    elif action == 'adm_add_admin_id' and int(user_id) in ADMINS:
        try:
            new_a = int(text)
            if new_a not in ADMINS:
                ADMINS.append(new_a)
                save_data()
                await send_photo_message(update.effective_chat.id, f"Admin `{new_a}` added successfully.", "HTML", get_admin_manage_menu(), context=context)
            else:
                await send_photo_message(update.effective_chat.id, 'Admin is already added.', "HTML", reply_markup=None, context=context)
        except:
            await send_photo_message(update.effective_chat.id, 'Please enter numeric IDs only.', "HTML", reply_markup=None, context=context)
        context.user_data['action'] = None
        return

    elif action == 'adm_set_rights' and int(user_id) in ADMINS:
        parts = text.split()
        if len(parts) >= 2:
            DEVELOPER_USER = parts[0]
            SOURCE_CHANNEL = parts[1]
            await send_photo_message(update.effective_chat.id, f"Permissions updated successfully!\n\nDeveloper: {DEVELOPER_USER}\nSource: {SOURCE_CHANNEL}", "HTML", get_admin_keyboard(), context=context)
        else:
            await send_photo_message(update.effective_chat.id, 'Please send the identifiers correctly prefixed with @', "HTML", reply_markup=None, context=context)
        context.user_data['action'] = None
        return

    if action == 'editing_pm_reply_text':
        user['pm_reply_text'] = text
        save_data()
        asyncio.create_task(start_user_clients(user_id))
        await send_photo_message(update.effective_chat.id, f"Private auto-reply template updated successfully!\n\nCurrent template:\n`{text}`", "HTML", get_pm_reply_keyboard(user_id), context=context)
        context.user_data['action'] = None
        return

    elif action == 'entering_user_pm_broadcast':
        context.user_data['action'] = None
        asyncio.create_task(user_pm_broadcast_worker(user_id, text, context))
        await send_photo_message(update.effective_chat.id, "Broadcasting started in your accounts' private chats!", "HTML", get_pm_reply_keyboard(user_id), context=context)
        return

    elif action == 'adding_reply_key':
        context.user_data['temp_reply_key'] = text
        context.user_data['action'] = 'adding_reply_text'
        await send_photo_message(update.effective_chat.id, f"Keyword (groups): `{text}`\n\nNow send the text you want the session to reply with instantly:", "HTML", reply_markup=None, context=context)
        return

    elif action == 'adding_reply_text':
        context.user_data['temp_reply_text'] = text
        texts = user.get('texts', [])
        kb = [[InlineKeyboardButton('📋 Apply to all templates', callback_data="select_reply_text_all", style="primary")]]
        
        for idx, txt in enumerate(texts):
            short_txt = txt[:25] + "..." if len(txt) > 25 else txt
            kb.append([InlineKeyboardButton(f"📝 Template [{idx+1}]: {short_txt}", callback_data=f"select_reply_text_{idx}")])
            
        await send_photo_message(update.effective_chat.id, 'Choose the template you want to assign this auto-reply to when replying:', "HTML", InlineKeyboardMarkup(kb), context=context)
        context.user_data['action'] = None
        return

    elif action == 'adding_text':
        if 'texts' not in user: user['texts'] = []
        user['texts'].append(text)
        save_data()
        await send_photo_message(update.effective_chat.id, f"Template added successfully!\n\nCurrent number of templates: {len(user['texts'])}", "HTML", get_texts_keyboard(), context=context)
        context.user_data['action'] = None
        return

    if action == 'pyro_phone':
        phone = text.replace(" ", "")
        session_path = os.path.join(SESSION_DIR, str(phone))
        client = Client(name=session_path, api_id=API_ID, api_hash=API_HASH)
        await client.connect()
        try:
            code_hash = await client.send_code(phone)
            PYRO_SESSIONS[user_id] = {"client": client, "phone": phone, "code_hash": code_hash.phone_code_hash}
            context.user_data['action'] = 'pyro_code'
            await send_photo_message(update.effective_chat.id, 'Step [2/3]: The code was sent successfully. Please enter the code here directly:', "HTML", reply_markup=None, context=context)
        except Exception:
            try: await client.disconnect()
            except: pass
            await send_photo_message(update.effective_chat.id, 'An error occurred while sending the code. Check the number and try again.', "HTML", get_main_keyboard(int(user_id)), context=context)
            context.user_data['action'] = None

    elif action == 'pyro_code':
        session_data = PYRO_SESSIONS.get(user_id)
        if not session_data:
            context.user_data['action'] = None
            return
            
        pure_code = text.replace(" ", "")
        client = session_data["client"]
        
        try:
            await client.sign_in(phone_number=session_data["phone"], phone_code_hash=session_data["code_hash"], phone_code=pure_code)
            user['accounts'].append({"phone": session_data["phone"]})
            save_data()
            register_session_reply_handler(client, str(user_id))
            ACTIVE_CLIENTS[str(session_data["phone"])] = client
            PYRO_SESSIONS.pop(user_id, None)
            context.user_data['action'] = None
            await send_photo_message(update.effective_chat.id, 'The account has been linked and logged in successfully and securely!', "HTML", get_main_keyboard(int(user_id)), context=context)
        except SessionPasswordNeeded:
            context.user_data['action'] = 'pyro_2fa'
            await send_photo_message(update.effective_chat.id, 'Step [3/3]: Your account is protected by two-step verification. Please send your account password now:', "HTML", reply_markup=None, context=context)
        except (PhoneCodeInvalid, PhoneCodeExpired):
            await send_photo_message(update.effective_chat.id, 'The code you sent is incorrect or expired. Please try again.', "HTML", reply_markup=None, context=context)

    elif action == 'pyro_2fa':
        session_data = PYRO_SESSIONS.get(user_id)
        if not session_data: return
        client = session_data["client"]
        
        try:
            await client.check_password(password=text)
            user['accounts'].append({"phone": session_data["phone"]})
            save_data()
            register_session_reply_handler(client, str(user_id))
            ACTIVE_CLIENTS[str(session_data["phone"])] = client
            PYRO_SESSIONS.pop(user_id, None)
            context.user_data['action'] = None
            await send_photo_message(update.effective_chat.id, 'Password verified and account linked successfully!', "HTML", get_main_keyboard(int(user_id)), context=context)
        except Exception:
            await send_photo_message(update.effective_chat.id, 'The password is incorrect. Try again:', "HTML", reply_markup=None, context=context)

    elif action == 'editing_time':
        try:
            user['interval'] = int(text)
            save_data()
            await send_photo_message(update.effective_chat.id, f"Successfully saved publishing interval change to ({user['interval']}) seconds.", "HTML", get_main_keyboard(int(user_id)), context=context)
        except: 
            await send_photo_message(update.effective_chat.id, 'Please enter a valid time in seconds (numbers only).', "HTML", reply_markup=None, context=context)
        context.user_data['action'] = None
        
    elif action == 'adding_group':
        grp_input = text
        if grp_input not in user['groups']:
            user['groups'].append(grp_input)
            save_data()
            await send_photo_message(update.effective_chat.id, 'Group added successfully to the posting list.', "HTML", get_groups_keyboard(), context=context)
        else:
            await send_photo_message(update.effective_chat.id, 'Group is already added.', "HTML", get_groups_keyboard(), context=context)
        context.user_data['action'] = None

def main():
    application = Application.builder().token(BOT_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_click))
    
    # Star payment handlers
    application.add_handler(PreCheckoutQueryHandler(precheckout_callback))
    application.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_callback))
    
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    application.run_polling()

if __name__ == '__main__':
    main()