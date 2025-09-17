from flask import Blueprint, render_template, redirect, url_for, flash
from user.routes import pending_requests
from bot_worker.spam_bot import start_spam_bot

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin', methods=['GET'])
def admin_panel():
    return render_template('admin.html', requests=pending_requests)

@admin_bp.route('/admin/approve/<user_id>')
def approve_request(user_id):
    if user_id in pending_requests:
        data = pending_requests[user_id]
        start_spam_bot(user_id, data["token"], data["group_id"], data["messages"], data["delay"])
        flash(f"✅ تمت الموافقة وبدأ البوت للمستخدم {user_id}", "success")
        del pending_requests[user_id]
    return redirect(url_for('admin.admin_panel'))

@admin_bp.route('/admin/reject/<user_id>')
def reject_request(user_id):
    if user_id in pending_requests:
        flash(f"❌ تم رفض طلب المستخدم {user_id}", "danger")
        del pending_requests[user_id]
    return redirect(url_for('admin.admin_panel'))
