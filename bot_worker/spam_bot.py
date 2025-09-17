import threading
import time
import telebot
import logging

logging.basicConfig(
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# قواعد البيانات للذاكرة (يمكن تعديلها لو حبيت DB حقيقية)
active_bots = {}  # {user_id: {group_id: SpamBotInstance}}

class SpamBot:
    def __init__(self, user_id, token, target_id, messages, delay):
        self.user_id = user_id
        self.token = token
        self.target_id = target_id
        self.messages = messages
        self.delay = delay
        self.running = False
        self.thread = None
        self.sent_count = 0
        self.bot_instance = telebot.TeleBot(token)

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._spam_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    def _spam_loop(self):
        while self.running:
            for msg in self.messages:
                if not self.running:
                    break
                try:
                    self.bot_instance.send_message(self.target_id, msg)
                    self.sent_count += 1
                except Exception as e:
                    logging.error(f"خطأ في الإرسال من {self.user_id} للمجموعة {self.target_id}: {e}")
                time.sleep(self.delay)

# -------- دوال مساعدة للتشغيل والإيقاف --------
def start_spamming(user_id, token, target_id, messages, delay):
    spam_bot = SpamBot(user_id, token, target_id, messages, delay)
    spam_bot.start()
    if user_id not in active_bots:
        active_bots[user_id] = {}
    active_bots[user_id][target_id] = spam_bot

def stop_spamming(user_id, target_id=None):
    if user_id in active_bots:
        if target_id:
            bot_data = active_bots[user_id].get(target_id)
            if bot_data:
                bot_data.stop()
                del active_bots[user_id][target_id]
        else:
            for t_id, bot_data in active_bots[user_id].items():
                bot_data.stop()
            del active_bots[user_id]
