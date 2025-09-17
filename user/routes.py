from flask import Blueprint, render_template, request, flash, redirect, url_for, session
import os

user_bp = Blueprint('user', __name__)
UPLOAD_FOLDER = 'data/'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

CHANNEL_USERNAME = "@MrData_Officail"
REQUIRED_REFERRALS = 5

pending_requests = {}  # {user_id: {"group_id":..., "messages":..., "delay":..., "token":...}}

def check_subscription(user_id):
    return True  # لاحقًا يمكن ربط Telegram API للتحقق فعليًا

@user_bp.route('/', methods=['GET', 'POST'])
def index():
    user_id = request.form.get('user_id', '123456')
    if not check_subscription(user_id):
        flash(f"❌ يجب الاشتراك في القناة {CHANNEL_USERNAME} لاستخدام الموقع.", "danger")
        return render_template('index.html')

    referrals = session.get("referrals", [])
    if len(referrals) < REQUIRED_REFERRALS:
        flash(f"❌ يجب الإشارة لـ {REQUIRED_REFERRALS} أشخاص لاستخدام الموقع.", "danger")
        return render_template('index.html')

    if request.method == 'POST':
        token = request.form['token']
        group_id = request.form['group_id']
        delay = float(request.form['delay'])
        file = request.files['messages_file']
        if file and file.filename.endswith('.txt'):
            filepath = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(filepath)
            messages = [line.strip() for line in open(filepath, 'r', encoding='utf-8') if line.strip()]

            pending_requests[user_id] = {
                "token": token,
                "group_id": group_id,
                "messages": messages,
                "delay": delay
            }

            flash('✅ تم رفع الطلب، انتظر موافقة الأدمن!', 'success')
        else:
            flash('❌ الملف يجب أن يكون TXT', 'danger')
    return render_template('index.html')

@user_bp.route('/stop')
def stop_bots():
    from bot_worker.spam_bot import stop_user_bots
    user_id = '123456'
    stop_user_bots(user_id)
    flash('🛑 تم إيقاف جميع البوتات الخاصة بك!', 'success')
    return redirect(url_for('user.index'))
