import asyncio
import json
import os
import time
import threading
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from telegram.constants import ParseMode
from flask import Flask

# ============================================================
# FLASK KEEP-ALIVE
# ============================================================
flask_app = Flask(__name__)

@flask_app.route('/')
def home():
    return "✅ Bot is Running!", 200

def run_flask():
    flask_app.run(host='0.0.0.0', port=8080)

threading.Thread(target=run_flask, daemon=True).start()
# ============================================================

# ===================== CONFIG =====================
BOT_TOKEN = '8723234796:AAFTXPX0mt8Mbf7-JM4Auh7oBfITrwKVEU8'
OWNER_IDS = {8394041476, 8396616795}
SUDO_USERS = set()
MAX_RAID_COUNT = 100000
MAX_SPAM_COUNT = 50000
MAX_STICKER_COUNT = 10000
BURST_SIZE = 500
CONCURRENT_TASKS = 500
BURST_RATE = 300
BURST_DURATION = 600
IGNORE_ALL_ERRORS = True
USERS_FILE = 'sudo_users.json'
STICKERS_FILE = 'saved_stickers.json'

# ===================== BOSS FONT MESSAGES =====================
NON_SUDO_WARNING = """𝗧𝗘𝗥𝗘 𝗕𝗔𝗔𝗣 𝗞𝗔 𝗕𝗢𝗧 𝗡𝗛𝗜 𝗛 𝗝𝗔𝗔 𝗣𝗘𝗟𝗘 𝗔𝗦𝗛𝗜𝗦𝗛 𝗞𝗢 𝗕𝗔𝗔𝗣 𝗕𝗢𝗟 𝗞𝗘 𝗔𝗔 𝗠𝗔𝗦𝗧 𝗧𝗔𝗚𝗗𝗔 𝗙𝗢𝗡𝗧 𝗠𝗘"""
SUDO_ADD_MSG = """𝗔𝗔𝗝 𝗦𝗘 𝗧𝗨 𝗔𝗦𝗛𝗜𝗦𝗛 𝗞𝗜 𝗕𝗘𝗧𝗔 𝗛 𝗝𝗔𝗔 𝗠𝗢𝗝 𝗠𝗔𝗔𝗥"""
OWNER_RAID_WARNING = """𝗢𝗥 𝗞𝗢𝗜 𝗢𝗪𝗡𝗘𝗥 𝗣𝗘 𝗥𝗔𝗜𝗗 𝗞𝗔𝗥𝗘 𝗧𝗢𝗛 𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗔 𝗕𝗛𝗢𝗦𝗗𝗔 𝗕𝗔𝗔𝗣 𝗣𝗘 𝗛𝗜 𝗥𝗔𝗜𝗗 𝗞𝗔𝗥𝗘𝗚𝗔"""
STOP_MSG = """𝗗𝗜𝗞𝗛𝗔 𝗗𝗜 𝗧𝗔𝗧𝗧𝗪 𝗧𝗨𝗡𝗘 𝗔𝗣𝗡𝗜 𝗔𝗨𝗞𝗔𝗧 😒😒"""

# ===================== RAID MESSAGES (300+ GAALIYAN) =====================
RAID_MESSAGES = [
    "𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗜 𝗖𝗛𝗨𝗧 𝗠𝗘𝗜𝗡 𝟭𝟬𝟬𝟬 𝗟𝗔𝗧𝗛𝗜 𝗗𝗔𝗔𝗟 𝗞𝗔𝗥 𝗖𝗛𝗨𝗗𝗔𝗜 𝗞𝗥𝗨𝗡𝗚𝗔 𝗔𝗨𝗥 𝗝𝗔𝗕 𝗪𝗢 𝗠𝗔𝗥𝗘𝗚𝗜 𝗧𝗢 𝗨𝗦𝗞𝗜 𝗟𝗔𝗦𝗛 𝗞𝗢 𝗚𝗔𝗔𝗡𝗩 𝗠𝗘𝗜𝗡 𝟱𝟬 𝗞𝗨𝗧𝗧𝗢 𝗞𝗘 𝗦𝗔𝗠𝗡𝗘 𝗡𝗔𝗡𝗚𝗔 𝗟𝗜𝗧𝗔𝗞𝗘 𝗖𝗛𝗢𝗗𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗕𝗘𝗛𝗡 𝗞𝗜 𝗖𝗛𝗨𝗧 𝗠𝗘𝗜𝗡 𝗔𝗚 𝗟𝗚𝗔 𝗞𝗔𝗥 𝟱𝟬𝟬 𝗟𝗜𝗧𝗔𝗥 𝗣𝗘𝗧𝗥𝗢𝗟 𝗗𝗔𝗔𝗟𝗨𝗡𝗚𝗔 𝗔𝗨𝗥 𝗝𝗔𝗟𝗧𝗘 𝗛𝗨𝗘 𝗨𝗦𝗞𝗢 𝟭𝟬𝟬 𝗔𝗗𝗠𝗜𝗢𝗡 𝗞𝗘 𝗕𝗜𝗖𝗛 𝗖𝗛𝗢𝗗𝗪𝗔𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗢 𝟭𝟬𝟬𝟬 𝗚𝗔𝗗𝗗𝗛𝗢𝗡 𝗦𝗘 𝗖𝗛𝗨𝗗𝗪𝗔 𝗞𝗔𝗥 𝗨𝗦𝗞𝗜 𝗖𝗛𝗨𝗧 𝗠𝗘𝗜𝗡 𝗖𝗛𝗔𝗖𝗛𝗨𝗡𝗗𝗥𝗘 𝗣𝗔𝗟𝗨𝗡𝗚𝗔 𝗔𝗨𝗥 𝗧𝗨 𝗗𝗘𝗞𝗛𝗧𝗔 𝗥𝗔𝗛𝗘𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗕𝗘𝗛𝗡 𝗞𝗜 𝗖𝗛𝗨𝗧 𝗞𝗢 𝗦𝗔𝗗𝗔𝗞 𝗣𝗘 𝟭𝟬𝟬 𝗧𝗥𝗨𝗖𝗞𝗢 𝗦𝗘 𝗞𝗨𝗖𝗛𝗟𝗪𝗔 𝗞𝗔𝗥 𝗣𝗜𝗦 𝗗𝗔𝗟𝗨𝗡𝗚𝗔 𝗔𝗨𝗥 𝗨𝗦𝗞𝗔 𝗞𝗘𝗖𝗛𝗨𝗣 𝗕𝗡𝗔 𝗞𝗔𝗥 𝗧𝗨𝗝𝗛𝗘 𝗣𝗜𝗟𝗔𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗜 𝗖𝗛𝗨𝗧 𝗠𝗘𝗜𝗡 𝗠𝗘𝗧𝗥𝗢 𝗧𝗥𝗔𝗜𝗡 𝗖𝗛𝗔𝗟𝗔 𝗞𝗔𝗥 𝗨𝗦𝗞𝗢 𝗘𝗞𝗦𝗣𝗥𝗘𝗦𝗪𝗘𝗬 𝗕𝗡𝗔 𝗗𝗔𝗟𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗕𝗘𝗛𝗡 𝗞𝗜 𝗚𝗔𝗡𝗗 𝗠𝗘𝗜𝗡 𝗘𝗜𝗙𝗙𝗘𝗟 𝗧𝗢𝗪𝗘𝗥 𝗚𝗛𝗨𝗦𝗔 𝗞𝗔𝗥 𝗨𝗦𝗞𝗢 𝗣𝗔𝗥𝗜𝗦 𝗞𝗔 𝗧𝗢𝗨𝗥𝗜𝗦𝗧 𝗦𝗣𝗢𝗧 𝗕𝗡𝗔 𝗗𝗔𝗟𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗜 𝗖𝗛𝗨𝗧 𝗦𝗘 𝟱𝟬𝟬𝟬 𝗕𝗔𝗖𝗖𝗛𝗘 𝗡𝗜𝗞𝗔𝗟 𝗞𝗔𝗥 𝗨𝗡𝗞𝗔 𝗖𝗛𝗜𝗟𝗗𝗥𝗘𝗡 𝗣𝗔𝗥𝗞 𝗕𝗡𝗔 𝗗𝗔𝗟𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗕𝗘𝗛𝗡 𝗞𝗜 𝗖𝗛𝗨𝗧 𝗠𝗘𝗜𝗡 𝟭𝟬𝟬𝟬 𝗦𝗨𝗔𝗥 𝗗𝗔𝗔𝗟 𝗞𝗔𝗥 𝗣𝗜𝗚 𝗙𝗔𝗥𝗠 𝗞𝗛𝗢𝗟 𝗗𝗔𝗟𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗜 𝗖𝗛𝗨𝗧 𝗞𝗢 𝟱𝟬 𝗞𝗠 𝗟𝗔𝗠𝗕𝗔 𝗖𝗛𝗢𝗥𝗔 𝗞𝗔𝗥 𝗞𝗘 𝗨𝗦𝗠𝗘𝗜𝗡 𝗛𝗜𝗡𝗗𝗠𝗔𝗛𝗔𝗦𝗔𝗚𝗔𝗥 𝗗𝗨𝗕𝗢 𝗗𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗕𝗘𝗛𝗡 𝗞𝗜 𝗖𝗛𝗨𝗧 𝗠𝗘𝗜𝗡 𝟭𝟬𝟬𝟬 𝗖𝗥𝗢𝗖𝗢𝗗𝗜𝗟𝗘 𝗗𝗔𝗔𝗟 𝗞𝗔𝗥 𝗠𝗚𝗠 𝗖𝗥𝗢𝗖 𝗣𝗔𝗥𝗞 𝗕𝗡𝗔 𝗗𝗔𝗟𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗜 𝗖𝗛𝗨𝗧 𝗠𝗘𝗜𝗡 𝟭𝟬𝟬𝟬 𝗟𝗜𝗧𝗥𝗘 𝗗𝗘𝗦𝗜 𝗚𝗛𝗘𝗘 𝗗𝗔𝗔𝗟 𝗞𝗔𝗥 𝗖𝗛𝗨𝗗𝗔𝗜 𝗙𝗥𝗬𝗘𝗥 𝗕𝗡𝗔 𝗗𝗔𝗟𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗕𝗘𝗛𝗡 𝗞𝗜 𝗖𝗛𝗨𝗧 𝗠𝗘𝗜𝗡 𝟱𝟬𝟬 𝗞𝗚 𝗟𝗢𝗛𝗔 𝗚𝗔𝗟𝗔 𝗞𝗔𝗥 𝗧𝗔𝗝𝗠𝗛𝗔𝗟 𝗞𝗔 𝗡𝗔𝗬𝗔 𝗠𝗜𝗡𝗔𝗥 𝗕𝗡𝗔 𝗗𝗔𝗟𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗜 𝗖𝗛𝗨𝗧 𝗦𝗘 𝟭𝟬𝟬𝟬 𝗟𝗜𝗧𝗥𝗘 𝗖𝗛𝗢𝗖𝗢𝗟𝗔𝗧𝗘 𝗦𝗬𝗥𝗨𝗣 𝗡𝗜𝗞𝗔𝗟 𝗞𝗔𝗥 𝗖𝗛𝗢𝗖𝗢𝗟𝗔𝗧𝗘 𝗙𝗔𝗖𝗧𝗢𝗥𝗬 𝗞𝗛𝗢𝗟 𝗗𝗔𝗟𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗕𝗘𝗛𝗡 𝗞𝗜 𝗚𝗔𝗡𝗗 𝗠𝗘𝗜𝗡 𝟭𝟬𝟬𝟬 𝗕𝗢𝗧𝗧𝗟𝗘 𝗖𝗢𝗖𝗔 𝗖𝗢𝗟𝗔 𝗗𝗔𝗔𝗟 𝗞𝗔𝗥 𝗖𝗢𝗟𝗔 𝗩𝗢𝗟𝗖𝗔𝗡𝗢 𝗕𝗡𝗔 𝗗𝗔𝗟𝗨𝗡𝗚𝗔",
    "𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗢 𝟱𝟬𝟬 𝗚𝗛𝗢𝗗𝗢𝗡 𝗦𝗘 𝗖𝗛𝗨𝗗𝗪𝗔 𝗞𝗔𝗥 𝗛𝗢𝗥𝗦𝗘 𝗣𝗢𝗪𝗘𝗥 𝗚𝗘𝗡𝗘𝗥𝗔𝗧𝗢𝗥 𝗕𝗡𝗔 𝗗𝗔𝗟𝗨𝗡𝗚𝗔",
]

# ===================== BOT CLASS (SPEED SAME) =====================
class UltimateRaidBot:
    def __init__(self):
        self.sudo_users = set()
        self.saved_stickers = []
        self.active_operations = {}
        self.message_queues = defaultdict(asyncio.Queue)
        self.stats = {
            'messages_sent': 0,
            'stickers_sent': 0,
            'start_time': time.time(),
            'errors': 0,
            'flood_bypass': 0,
            'successful_batches': 0,
            'burst_messages': 0,
            'raid_messages_used': 0
        }
        self.running = True
        self.workers = []
        self.session_pool = []
        self.request_semaphore = asyncio.Semaphore(5000)
        self.burst_sessions = {}
        self.raid_messages = RAID_MESSAGES
        self.muted_chats = {}
        
    async def init_session_pool(self):
        connector = aiohttp.TCPConnector(
            limit=0,
            ttl_dns_cache=300,
            force_close=False,
            enable_cleanup_closed=True,
            ssl=False
        )
        for i in range(200):
            session = aiohttp.ClientSession(
                connector=connector,
                timeout=aiohttp.ClientTimeout(total=30, connect=5)
            )
            self.session_pool.append(session)
        print(f"✅ Initialized {len(self.session_pool)} connection pool")
        return True
        
    async def ultra_fast_send(self, context, chat_id: int, messages: List[str], is_sticker: bool = False) -> int:
        sent = 0
        tasks = []
        
        async with self.request_semaphore:
            for msg in messages:
                if is_sticker:
                    tasks.append(self.send_with_flood_bypass(
                        context.bot.send_sticker, 
                        chat_id=chat_id, 
                        sticker=msg
                    ))
                else:
                    tasks.append(self.send_with_flood_bypass(
                        context.bot.send_message, 
                        chat_id=chat_id, 
                        text=msg,
                        parse_mode=ParseMode.MARKDOWN,
                        disable_web_page_preview=True
                    ))
            
            if tasks:
                chunk_size = 500
                for i in range(0, len(tasks), chunk_size):
                    chunk = tasks[i:i+chunk_size]
                    results = await asyncio.gather(*chunk, return_exceptions=True)
                    
                    for result in results:
                        if not isinstance(result, Exception):
                            sent += 1
                        else:
                            self.stats['errors'] += 1
                            if 'Flood' in str(result):
                                self.stats['flood_bypass'] += 1
                    
                    await asyncio.sleep(0)
        
        if is_sticker:
            self.stats['stickers_sent'] += sent
        else:
            self.stats['messages_sent'] += sent
        
        self.stats['successful_batches'] += 1
        return sent
    
    async def send_with_flood_bypass(self, func, **kwargs):
        try:
            return await func(**kwargs)
        except Exception as e:
            if 'Flood' in str(e):
                self.stats['flood_bypass'] += 1
                return None
            elif IGNORE_ALL_ERRORS:
                self.stats['errors'] += 1
                return None
            else:
                raise e
    
    def get_target_mention(self, target_user_id: int, target_name: str, username: str = None) -> str:
        if target_user_id:
            return f"[{target_name}](tg://user?id={target_user_id})"
        elif username:
            return f"@{username}"
        else:
            return target_name
    
    def is_sudo(self, user_id):
        return user_id in OWNER_IDS or user_id in self.sudo_users
    
    async def add_sudo(self, user_id):
        if user_id in OWNER_IDS:
            return False
        self.sudo_users.add(user_id)
        await self.save_sudo()
        return True
    
    async def remove_sudo(self, user_id):
        if user_id in OWNER_IDS:
            return False
        if user_id in self.sudo_users:
            self.sudo_users.remove(user_id)
            await self.save_sudo()
            return True
        return False
    
    async def save_sudo(self):
        try:
            data = {'sudo_users': list(self.sudo_users)}
            with open(USERS_FILE, 'w') as f:
                json.dump(data, f, indent=2)
        except:
            pass
    
    def load_sudo(self):
        try:
            if os.path.exists(USERS_FILE):
                with open(USERS_FILE, 'r') as f:
                    data = json.load(f)
                    self.sudo_users = set(data.get('sudo_users', []))
            for owner in OWNER_IDS:
                self.sudo_users.add(owner)
            print(f"✅ Loaded {len(self.sudo_users)} sudo users")
        except:
            for owner in OWNER_IDS:
                self.sudo_users.add(owner)
    
    async def ultra_raid_worker(self, chat_id, target_name, target_id, target_username, count, context):
        if target_id in OWNER_IDS:
            await self.safe_send(context, chat_id, OWNER_RAID_WARNING)
            return
        
        sent = 0
        start_time = time.time()
        op_id = f"raid_{chat_id}_{int(time.time())}"
        self.active_operations[op_id] = {'stop': False, 'type': 'raid'}
        
        try:
            mention = self.get_target_mention(target_id, target_name, target_username)
            
            all_messages = []
            raid_len = len(self.raid_messages)
            for i in range(count):
                all_messages.append(f"{mention} {self.raid_messages[i % raid_len]}")
            
            batch_size = BURST_SIZE * 20
            status_interval = min(10000, count // 10)
            
            for i in range(0, len(all_messages), batch_size):
                if self.active_operations.get(op_id, {}).get('stop', False):
                    break
                
                batch = all_messages[i:i+batch_size]
                batch_sent = await self.ultra_fast_send(context, chat_id, batch, False)
                sent += batch_sent
                
                if sent >= status_interval and sent % status_interval < batch_size:
                    elapsed = time.time() - start_time
                    speed = sent / elapsed if elapsed > 0 else 0
                    asyncio.create_task(
                        self.safe_send(context, chat_id, 
                            f"⚡️ RAID: {sent}/{count} | {speed:.0f}/s")
                    )
            
            elapsed = time.time() - start_time
            speed = sent / elapsed if elapsed > 0 else 0
            await self.safe_send(context, chat_id, 
                f"✅ **RAID COMPLETE**\n"
                f"• Sent: {sent:,}\n"
                f"• Speed: {speed:,.0f} msgs/s\n"
                f"• Target: {mention}\n"
                f"• Time: {elapsed:.1f}s")
            
        except Exception as e:
            print(f"Raid error: {e}")
        finally:
            if op_id in self.active_operations:
                del self.active_operations[op_id]
    
    async def burst_worker(self, chat_id, rate, duration, context, session_id, target_id=None, target_name=None, target_username=None):
        if target_id in OWNER_IDS:
            await self.safe_send(context, chat_id, OWNER_RAID_WARNING)
            return
        
        sent = 0
        start_time = time.time()
        end_time = start_time + duration
        total_messages = rate * duration
        
        self.active_operations[session_id] = {'stop': False, 'type': 'burst'}
        self.burst_sessions[session_id] = {
            'chat_id': chat_id,
            'sent': 0,
            'start_time': start_time,
            'rate': rate,
            'duration': duration,
            'target_id': target_id,
            'target_name': target_name,
            'target_username': target_username
        }
        
        mention = ""
        if target_id or target_name or target_username:
            mention = self.get_target_mention(target_id, target_name, target_username) + " "
        
        try:
            minutes = duration / 60
            await self.safe_send(context, chat_id, 
                f"⚡️ **10x DESTRUCTIVE BURST MODE** ⚡️\n"
                f"• Rate: {rate} msgs/sec\n"
                f"• Duration: {duration} seconds ({minutes:.1f} minutes)\n"
                f"• Total: {total_messages:,} messages\n"
                f"• Running continuously...")
            
            last_status = time.time()
            status_interval = 5
            raid_len = len(self.raid_messages)
            message_index = 0
            target_time_per_msg = 1.0 / rate
            batch_size = min(20, rate)
            
            while time.time() < end_time and not self.active_operations[session_id]['stop']:
                cycle_start = time.time()
                
                batch = []
                for i in range(batch_size):
                    raid_msg = self.raid_messages[message_index % raid_len]
                    if mention:
                        batch.append(f"{mention}{raid_msg}")
                    else:
                        batch.append(raid_msg)
                    message_index += 1
                
                batch_sent = await self.ultra_fast_send(context, chat_id, batch, False)
                sent += batch_sent
                self.burst_sessions[session_id]['sent'] = sent
                self.stats['burst_messages'] += batch_sent
                self.stats['raid_messages_used'] += batch_sent
                
                cycle_time = time.time() - cycle_start
                target_time_for_batch = batch_size * target_time_per_msg
                sleep_time = max(0, target_time_for_batch - cycle_time)
                
                if time.time() - last_status >= status_interval:
                    elapsed = time.time() - start_time
                    current_rate = sent / elapsed if elapsed > 0 else 0
                    remaining = max(0, end_time - time.time())
                    progress = (elapsed / duration) * 100
                    progress_bar = self.create_progress_bar(progress, 20)
                    
                    await self.safe_send(context, chat_id,
                        f"💥 **BURST RUNNING** [{progress_bar}] {progress:.1f}%\n"
                        f"• Sent: {sent:,}/{total_messages:,}\n"
                        f"• Rate: {current_rate:.0f}/sec\n"
                        f"• Time Left: {remaining:.0f}s")
                    
                    last_status = time.time()
                
                if sleep_time > 0:
                    await asyncio.sleep(sleep_time)
            
            elapsed = time.time() - start_time
            final_rate = sent / elapsed if elapsed > 0 else 0
            
            if self.active_operations[session_id]['stop']:
                status_msg = "🛑 **BURST STOPPED EARLY**"
            else:
                status_msg = "✅ **BURST COMPLETED**"
            
            await self.safe_send(context, chat_id,
                f"{status_msg}\n"
                f"• Sent: {sent:,} messages\n"
                f"• Average Rate: {final_rate:.0f}/sec")
            
        except Exception as e:
            print(f"Burst error: {e}")
            await self.safe_send(context, chat_id, f"❌ Burst error: {str(e)[:100]}")
        finally:
            if session_id in self.active_operations:
                del self.active_operations[session_id]
            if session_id in self.burst_sessions:
                del self.burst_sessions[session_id]
    
    def create_progress_bar(self, percentage: float, length: int = 20) -> str:
        filled = int(length * percentage / 100)
        return '█' * filled + '░' * (length - filled)
    
    async def ultra_spam_worker(self, chat_id, text, count, context):
        sent = 0
        start_time = time.time()
        op_id = f"spam_{chat_id}_{int(time.time())}"
        self.active_operations[op_id] = {'stop': False, 'type': 'spam'}
        
        try:
            all_messages = [text] * count
            batch_size = BURST_SIZE * 20
            status_interval = min(10000, count // 10)
            
            for i in range(0, len(all_messages), batch_size):
                if self.active_operations.get(op_id, {}).get('stop', False):
                    break
                
                batch = all_messages[i:i+batch_size]
                batch_sent = await self.ultra_fast_send(context, chat_id, batch, False)
                sent += batch_sent
                
                if sent >= status_interval and sent % status_interval < batch_size:
                    elapsed = time.time() - start_time
                    speed = sent / elapsed if elapsed > 0 else 0
                    asyncio.create_task(
                        self.safe_send(context, chat_id, f"⚡️ SPAM: {sent}/{count} | {speed:.0f}/s")
                    )
            
            elapsed = time.time() - start_time
            speed = sent / elapsed if elapsed > 0 else 0
            await self.safe_send(context, chat_id, 
                f"✅ **SPAM COMPLETE**\n"
                f"• Sent: {sent:,}\n"
                f"• Speed: {speed:,.0f} msgs/s\n"
                f"• Time: {elapsed:.1f}s")
            
        except Exception as e:
            print(f"Spam error: {e}")
        finally:
            if op_id in self.active_operations:
                del self.active_operations[op_id]
    
    async def ultra_sticker_worker(self, chat_id, count, context):
        if not self.saved_stickers:
            await self.safe_send(context, chat_id, "❌ No stickers saved!")
            return
        
        sent = 0
        start_time = time.time()
        op_id = f"sticker_{chat_id}_{int(time.time())}"
        self.active_operations[op_id] = {'stop': False, 'type': 'sticker'}
        
        try:
            sticker_count = len(self.saved_stickers)
            all_stickers = []
            for i in range(count):
                all_stickers.append(self.saved_stickers[i % sticker_count])
            
            batch_size = BURST_SIZE * 10
            status_interval = min(2000, count // 10)
            
            for i in range(0, len(all_stickers), batch_size):
                if self.active_operations.get(op_id, {}).get('stop', False):
                    break
                
                batch = all_stickers[i:i+batch_size]
                batch_sent = await self.ultra_fast_send(context, chat_id, batch, True)
                sent += batch_sent
                
                if sent >= status_interval and sent % status_interval < batch_size:
                    elapsed = time.time() - start_time
                    speed = sent / elapsed if elapsed > 0 else 0
                    asyncio.create_task(
                        self.safe_send(context, chat_id, f"⚡️ STICKERS: {sent}/{count} | {speed:.0f}/s")
                    )
            
            elapsed = time.time() - start_time
            speed = sent / elapsed if elapsed > 0 else 0
            await self.safe_send(context, chat_id, 
                f"✅ **STICKERS COMPLETE**\n"
                f"• Sent: {sent:,}\n"
                f"• Speed: {speed:,.0f} stickers/s\n"
                f"• Time: {elapsed:.1f}s")
            
        except Exception as e:
            print(f"Sticker error: {e}")
        finally:
            if op_id in self.active_operations:
                del self.active_operations[op_id]
    
    async def safe_send(self, context, chat_id, text):
        try:
            await context.bot.send_message(chat_id=chat_id, text=text, parse_mode=ParseMode.MARKDOWN)
        except:
            pass

bot = UltimateRaidBot()

# ===================== /start COMMAND WITH BUTTONS =====================
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("ʜᴇʟᴩ ᴄᴍᴅ", callback_data="help_cmd"),
            InlineKeyboardButton("ꜱᴜᴩᴩᴏʀᴛ", callback_data="support_cmd")
        ],
        [
            InlineKeyboardButton("ᴅᴇᴠᴇʟᴏᴩᴇʀ", callback_data="developer_cmd"),
            InlineKeyboardButton("ᴀʙᴏᴜᴛ", callback_data="about_cmd")
        ],
        [
            InlineKeyboardButton("ᴄʟɪᴄᴋ ʜᴇʀᴇ ᴀɴᴅ ꜱᴇᴇ ᴍᴀɢɪᴄ", callback_data="magic_cmd")
        ]
    ]
    
    await update.message.reply_text(
        "🔥 **ᴜʟᴛɪᴍᴀᴛᴇ ʀᴀɪᴅ ʙᴏᴛ** 🔥\n\n"
        "ᴘᴏᴡᴇʀᴇᴅ ʙʏ @ʟʟ_ɴᴀɢᴜᴍᴏ_ʟʟ\n\n"
        "**ᴄᴏᴍᴍᴀɴᴅꜱ:**\n"
        "• `.ʀᴀɪᴅ 10000 @ᴜꜱᴇʀ` - ʀᴀɪᴅ ᴛᴀʀɢᴇᴛ\n"
        "• `.ꜱᴘᴀᴍ 50000 ᴛᴇxᴛ` - ꜱᴘᴀᴍ ᴄʜᴀᴛ\n"
        "• `.ʙᴜʀꜱᴛ 300 600 @ᴜꜱᴇʀ` - 10x ʙᴜʀꜱᴛ\n"
        "• `.ꜱᴛᴏᴩ` - ꜱᴛᴏᴘ ᴀᴄᴛɪᴠᴇ ᴏᴩᴇʀᴀᴛɪᴏɴ\n"
        "• `.ᴄʜᴜᴩ` - ᴍᴜᴛᴇ ᴄʜᴀᴛ\n"
        "• `.ʙᴏʟ` - ᴜɴᴍᴜᴛᴇ ᴄʜᴀᴛ\n"
        "• `/ᴀᴅᴅꜱᴜᴅᴏ` - ᴀᴅᴅ ꜱᴜᴅᴏ ᴜꜱᴇʀ\n"
        "• `/ᴅɪꜱꜱᴜᴅᴏ` - ʀᴇᴍᴏᴠᴇ ꜱᴜᴅᴏ",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ===================== BUTTON CALLBACKS =====================
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = update.effective_user.id
    
    if not bot.is_sudo(user_id):
        await query.answer()
        await query.edit_message_text(NON_SUDO_WARNING, parse_mode=ParseMode.MARKDOWN)
        return
    
    await query.answer()
    
    if query.data == "help_cmd":
        await query.edit_message_text(
            "**ʜᴇʟᴩ ᴄᴍᴅ**\n\n"
            "**.ʀᴀɪᴅ <ᴄᴏᴜɴᴛ> <@ᴜꜱᴇʀ>**\n"
            "→ ᴛᴀʀɢᴇᴛ ᴜꜱᴇʀ ᴋᴏ ʀᴀɪᴅ ᴋᴀʀᴇɢᴀ\n\n"
            "**.ꜱᴘᴀᴍ <ᴄᴏᴜɴᴛ> <ᴛᴇxᴛ>**\n"
            "→ ᴄʜᴀᴛ ᴍᴇ ᴛᴇxᴛ ꜱᴘᴀᴍ ᴋᴀʀᴇɢᴀ\n\n"
            "**.ʙᴜʀꜱᴛ <ʀᴀᴛᴇ> <ᴅᴜʀᴀᴛɪᴏɴ> <@ᴜꜱᴇʀ>**\n"
            "→ 10x ʙᴜʀꜱᴛ ᴍᴏᴅᴇ\n\n"
            "**.ꜱᴛᴏᴩ**\n"
            "→ ᴀᴄᴛɪᴠᴇ ᴏᴩᴇʀᴀᴛɪᴏɴ ʀᴏᴋᴇɢᴀ\n\n"
            "**.ᴄʜᴜᴩ**\n"
            "→ ᴄʜᴀᴛ ᴋᴏ ᴍᴜᴛᴇ ᴋᴀʀᴇɢᴀ\n\n"
            "**.ʙᴏʟ**\n"
            "→ ᴄʜᴀᴛ ᴋᴏ ᴜɴᴍᴜᴛᴇ ᴋᴀʀᴇɢᴀ",
            parse_mode=ParseMode.MARKDOWN
        )
    
    elif query.data == "support_cmd":
        await query.edit_message_text(
            "**ꜱᴜᴩᴩᴏʀᴛ**\n\n"
            "ᴊᴏɪɴ ᴏᴜʀ ꜱᴜᴩᴩᴏʀᴛ ɢʀᴏᴜᴩ:\n"
            "🔗 [ʀɪɴɴᴇɢᴀɴ ᴀɴɪᴍᴇ ɢʀᴏᴜᴩ](https://t.me/Rinnegan_anime_group)",
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True
        )
    
    elif query.data == "developer_cmd":
        await query.edit_message_text(
            "**ᴅᴇᴠᴇʟᴏᴩᴇʀ**\n\n"
            "👨‍💻 **ɴᴀɢᴜᴍᴏ**\n"
            "ᴛᴇʟᴇɢʀᴀᴍ: @ʟʟ_ɴᴀɢᴜᴍᴏ_ʟʟ",
            parse_mode=ParseMode.MARKDOWN
        )
    
    elif query.data == "about_cmd":
        await query.edit_message_text(
            "**ᴀʙᴏᴜᴛ**\n\n"
            "🔥 **ᴜʟᴛɪᴍᴀᴛᴇ ʀᴀɪᴅ ʙᴏᴛ** 🔥\n\n"
            "• ᴠᴇʀꜱɪᴏɴ: 10x ᴅᴇꜱᴛʀᴜᴄᴛɪᴠᴇ\n"
            "• ᴘᴏᴡᴇʀᴇᴅ ʙʏ @ʟʟ_ɴᴀɢᴜᴍᴏ_ʟʟ\n"
            "• ʟɪᴄᴇɴꜱᴇ: ᴘʀɪᴠᴀᴛᴇ ᴜꜱᴇ\n\n"
            "🔗 [ᴊᴏɪɴ ᴏᴜʀ ɢʀᴏᴜᴩ](https://t.me/Rinnegan_anime_group)",
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True
        )
    
    elif query.data == "magic_cmd":
        await query.edit_message_text(
            "**✨ ᴍᴀɢɪᴄ ʜᴏʜᴀ ✨**\n\n"
            "ʏᴇ ʙᴏᴛ ᴀᴘɴᴇ ɢʀᴏᴜᴩ ᴍᴇ ᴀᴅᴅ ᴋᴀʀᴇɴ:\n\n"
            "1️⃣ ᴏᴩᴇɴ ʏᴏᴜʀ ɢʀᴏᴜᴩ\n"
            "2️⃣ ᴄʟɪᴄᴋ ᴏɴ ᴀᴅᴅ ᴍᴇᴍʙᴇʀ\n"
            "3️⃣ ꜱᴇᴀʀᴄʜ @ʏᴏᴜʀ_ʙᴏᴛ_ᴜꜱᴇʀɴᴀᴍᴇ\n"
            "4️⃣ ᴀᴅᴅ ᴛᴏ ɢʀᴏᴜᴩ\n\n"
            "**ᴘᴏᴡᴇʀᴇᴅ ʙʏ @ʟʟ_ɴᴀɢᴜᴍᴏ_ʟʟ**",
            parse_mode=ParseMode.MARKDOWN
        )

# ===================== ADDSUDO/DISSUDO =====================
async def add_sudo_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if user_id not in OWNER_IDS:
        await update.message.reply_text(NON_SUDO_WARNING, parse_mode=ParseMode.MARKDOWN)
        return
    
    if not context.args:
        await update.message.reply_text("**ᴜꜱᴀɢᴇ:** `/ᴀᴅᴅꜱᴜᴅᴏ <ᴜꜱᴇʀ_ɪᴅ>`")
        return
    
    try:
        target_id = int(context.args[0])
        if target_id in OWNER_IDS:
            await update.message.reply_text("❌ ᴄᴀɴɴᴏᴛ ᴀᴅᴅ ᴏᴡɴᴇʀ!")
            return
        
        if await bot.add_sudo(target_id):
            await update.message.reply_text(SUDO_ADD_MSG, parse_mode=ParseMode.MARKDOWN)
        else:
            await update.message.reply_text("❌ ꜰᴀɪʟᴇᴅ")
    except ValueError:
        await update.message.reply_text("❌ ɪɴᴠᴀʟɪᴅ ɪᴅ!")

async def dissudo_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if user_id not in OWNER_IDS:
        await update.message.reply_text(NON_SUDO_WARNING, parse_mode=ParseMode.MARKDOWN)
        return
    
    if not context.args:
        await update.message.reply_text("**ᴜꜱᴀɢᴇ:** `/ᴅɪꜱꜱᴜᴅᴏ <ᴜꜱᴇʀ_ɪᴅ>`")
        return
    
    try:
        target_id = int(context.args[0])
        if target_id in OWNER_IDS:
            await update.message.reply_text("❌ ᴄᴀɴɴᴏᴛ ʀᴇᴍᴏᴠᴇ ᴏᴡɴᴇʀ!")
            return
        
        if await bot.remove_sudo(target_id):
            await update.message.reply_text("✅ **ꜱᴜᴅᴏ ʀᴇᴍᴏᴠᴇᴅ!**")
        else:
            await update.message.reply_text("❌ ɴᴏᴛ ɪɴ ꜱᴜᴅᴏ ʟɪꜱᴛ")
    except ValueError:
        await update.message.reply_text("❌ ɪɴᴠᴀʟɪᴅ ɪᴅ!")

# ===================== DOT COMMANDS =====================
async def handle_dot_commands(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    text = update.message.text.strip()
    
    if not bot.is_sudo(user_id):
        await update.message.reply_text(NON_SUDO_WARNING, parse_mode=ParseMode.MARKDOWN)
        return
    
    # .raid command
    if text.startswith('.raid'):
        parts = text.split()
        
        target_name = None
        target_id = None
        target_username = None
        count = 10000
        
        for part in parts:
            if part.startswith('@'):
                target_username = part[1:]
                if update.message.reply_to_message:
                    target = update.message.reply_to_message.from_user
                    target_name = target.first_name
                    target_id = target.id
                else:
                    target_name = part
            elif part.isdigit():
                count = min(int(part), MAX_RAID_COUNT)
        
        if not target_name and update.message.reply_to_message:
            target = update.message.reply_to_message.from_user
            target_name = target.first_name
            target_id = target.id
            target_username = target.username
        
        if not target_name:
            await update.message.reply_text(
                "📌 **ᴜꜱᴀɢᴇ:**\n"
                "• ᴇᴩʟʏ ᴛᴏ ᴜꜱᴇʀ: `.ʀᴀɪᴅ 10000`\n"
                "• ᴡɪᴛʜ ᴜꜱᴇʀɴᴀᴍᴇ: `.ʀᴀɪᴅ 10000 @ᴜꜱᴇʀ`"
            )
            return
        
        await update.message.reply_text(f"⚡️ **RAID** x{count:,} at {target_name}")
        asyncio.create_task(bot.ultra_raid_worker(chat_id, target_name, target_id, target_username, count, context))
    
    # .spam command
    elif text.startswith('.spam'):
        parts = text.split()
        if len(parts) < 3:
            await update.message.reply_text("📌 ᴜꜱᴀɢᴇ: `.ꜱᴘᴀᴍ 50000 ʏᴏᴜʀ ᴛᴇxᴛ ʜᴇʀᴇ`")
            return
        
        try:
            count = min(int(parts[1]), MAX_SPAM_COUNT)
        except:
            count = 10000
        
        spam_text = " ".join(parts[2:])
        
        await update.message.reply_text(f"⚡️ **ULTRA SPAM** x{count:,}")
        asyncio.create_task(bot.ultra_spam_worker(chat_id, spam_text, count, context))
    
    # .burst command
    elif text.startswith('.burst'):
        parts = text.split()
        
        if len(parts) < 3:
            await update.message.reply_text(
                "❌ **ɪɴᴠᴀʟɪᴅ ꜰᴏʀᴍᴀᴛ!**\n\n"
                "**.ʙᴜʀꜱᴛ 300 600 @ᴜꜱᴇʀ**\n"
                "**.ʙᴜʀꜱᴛ 300 600**"
            )
            return
        
        try:
            rate = None
            duration = None
            target_name = None
            target_id = None
            target_username = None
            
            for part in parts:
                if part.startswith('@'):
                    target_username = part[1:]
                    if update.message.reply_to_message:
                        target = update.message.reply_to_message.from_user
                        target_name = target.first_name
                        target_id = target.id
                    else:
                        target_name = part
                elif part.isdigit() and rate is None:
                    rate = int(part)
                elif part.isdigit() and duration is None:
                    duration = int(part)
            
            if not target_name and update.message.reply_to_message:
                target = update.message.reply_to_message.from_user
                target_name = target.first_name
                target_id = target.id
                target_username = target.username
            
            if rate is None or duration is None:
                await update.message.reply_text("❌ ᴩʟᴇᴀꜱᴇ ꜱᴩᴇᴄɪꜰʏ ʀᴀᴛᴇ ᴀɴᴅ ᴅᴜʀᴀᴛɪᴏɴ!")
                return
            
            session_id = f"burst_{chat_id}_{int(time.time())}"
            
            await update.message.reply_text(
                f"💥 **10x BURST STARTED** 💥\n"
                f"• Rate: {rate} msgs/sec\n"
                f"• Duration: {duration} seconds\n"
                f"• Total: {rate * duration:,} messages"
            )
            
            asyncio.create_task(
                bot.burst_worker(
                    chat_id, rate, duration, context, session_id,
                    target_id, target_name, target_username
                )
            )
            
        except ValueError:
            await update.message.reply_text("❌ ʀᴀᴛᴇ ᴀɴᴅ ᴅᴜʀᴀᴛɪᴏɴ ᴍᴜꜱᴛ ʙᴇ ɴᴜᴍʙᴇʀꜱ!")
    
    # .stop command
    elif text == '.stop':
        stopped = 0
        for op_id, op_data in list(bot.active_operations.items()):
            if str(chat_id) in op_id:
                bot.active_operations[op_id]['stop'] = True
                stopped += 1
        
        user_mention = f"[{update.effective_user.first_name}](tg://user?id={user_id})"
        await update.message.reply_text(
            f"{STOP_MSG}\n\n"
            f"🛑 **ꜱᴛᴏᴩᴩᴇᴅ ʙʏ:** {user_mention}\n"
            f"• {stopped} ᴏᴩᴇʀᴀᴛɪᴏɴ(ꜱ)",
            parse_mode=ParseMode.MARKDOWN
        )
    
    # .chup command
    elif text == '.chup':
        bot.muted_chats[chat_id] = True
        await update.message.reply_text("🔇 **CHUP!** ᴀʟʟ ᴍᴇꜱꜱᴀɢᴇꜱ ᴡɪʟʟ ʙᴇ ᴅᴇʟᴇᴛᴇᴅ!")
    
    # .bol command
    elif text == '.bol':
        if chat_id in bot.muted_chats:
            del bot.muted_chats[chat_id]
        await update.message.reply_text("🔊 **BOL!** ᴄʜᴀᴛ ɪꜱ ᴜɴᴍᴜᴛᴇᴅ!")
    
    # .sticker command
    elif text.startswith('.sticker'):
        if not bot.saved_stickers:
            await update.message.reply_text("❌ ɴᴏ ꜱᴛɪᴄᴋᴇʀꜱ ꜱᴀᴠᴇᴅ!")
            return
        
        parts = text.split()
        try:
            count = min(int(parts[1]) if len(parts) > 1 else 5000, MAX_STICKER_COUNT)
        except:
            count = 5000
        
        await update.message.reply_text(f"⚡️ **ULTRA STICKERS** x{count:,}")
        asyncio.create_task(bot.ultra_sticker_worker(chat_id, count, context))
    
    # .addsticker command
    elif text == '.addsticker':
        if not update.message.reply_to_message or not update.message.reply_to_message.sticker:
            await update.message.reply_text("📌 ʀᴇᴩʟʏ ᴛᴏ ᴀ ꜱᴛɪᴄᴋᴇʀ ᴛᴏ ꜱᴀᴠᴇ ɪᴛ!")
            return
        
        sticker = update.message.reply_to_message.sticker
        if sticker.file_id not in bot.saved_stickers:
            bot.saved_stickers.append(sticker.file_id)
            await bot.save_sudo()
            await update.message.reply_text(f"✅ **STICKER SAVED!**\n📦 Total: {len(bot.saved_stickers)}")
        else:
            await update.message.reply_text("⚠️ ꜱᴛɪᴄᴋᴇʀ ᴀʟʀᴇᴀᴅʏ ꜱᴀᴠᴇᴅ!")

# ===================== MAIN =====================
def main():
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║     ULTIMATE RAID BOT - POWERED BY @ll_NAGUMO_ll        ║
    ║     OWNER: Ashish                                      ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    bot.load_sudo()
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("addsudo", add_sudo_command))
    app.add_handler(CommandHandler("dissudo", dissudo_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex(r'^\.'), handle_dot_commands))
    
    print("✅ BOT RUNNING...")
    app.run_polling(drop_pending_updates=True)

if __name__ == '__main__':
    main()
