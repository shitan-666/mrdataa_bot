import telebot
from bot_worker.spam_bot import start_spam_bot, active_bots
from user.routes import pending_requests

ADMIN_BOT_TOKEN = "8413809289:AAGipoRRhCXR2yob2WioScBLFwuJPzcqHeo"
ADMIN_ID = 8009192815
bot = telebot.TeleBot(ADMIN_BOT_TOKEN)

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    data = call.data
    parts = data.split("_")
    action = parts[0]
    user_id = parts[1]

    if call.from_user.id != ADMIN_ID:
        bot.answer_callback_query(call.id, "❌ ليس لديك صلاحية")
        return

    if user_id not in pending_requests:
        bot.answer_callback_query(call.id, "❌ هذا الطلب غير موجود")
        return

    request_data = pending_requests[user_id]

    if action == "approve":
        start_spam_bot(user_id, request_data["token"], request_data["group_id"], request_data["messages"], request_data["delay"])
        bot.send_message(int(user_id), f"✅ تم الموافقة وبدأ الإرسال في المجموعة {request_data['group_id']}")
        bot.edit_message_text("✅ تمت الموافقة وبدأ الإرسال", call.message.chat.id, call.message.message_id)
        del pending_requests[user_id]
    elif action == "reject":
        bot.send_message(int(user_id), f"❌ تم رفض طلبك من الأدمن للمجموعة {request_data['group_id']}")
        bot.edit_message_text("❌ تم الرفض", call.message.chat.id, call.message.message_id)
        del pending_requests[user_id]

bot.infinity_polling()
