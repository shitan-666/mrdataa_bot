from flask import Flask, render_template, request, redirect, url_for, flash, session
import os
from bot_worker.spam_bot import SpamBot, start_spamming, stop_spamming

app = Flask(__name__)
app.secret_key = "supersecretkey"

ADMIN_PASSWORD = "shitan"  # كلمة السر للأدمن

# قواعد البيانات البسيطة في الذاكرة
pending_requests = {}  # {user_id: {"token":..., "groups":{group_id:{messages, delay}}}}
active_bots = {}       # {user_id: {group_id: SpamBotInstance}}

# ---------------- صفحة المستخدم ----------------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        token = request.form.get("token")
        group_id = request.form.get("group_id")
        delay = float(request.form.get("delay", 1))
        messages_file = request.files.get("messages_file")

        if not messages_file:
            flash("❌ الرجاء رفع ملف TXT بالرسائل", "danger")
            return redirect(url_for("index"))

        messages = [line for line in messages_file.read().decode("utf-8").splitlines() if line.strip()]

        # معرف المستخدم سيكون عنوان IP مؤقت
        user_id = request.remote_addr

        pending_requests[user_id] = {
            "token": token,
            "groups": {
                group_id: {
                    "messages": messages,
                    "delay": delay
                }
            }
        }

        flash("✅ تم إرسال طلبك للأدمن. انتظر الموافقة.", "success")
        return redirect(url_for("index"))

    return render_template("index.html")


# ---------------- صفحة الأدمن مع حماية كلمة السر ----------------
@app.route("/admin", methods=["GET", "POST"])
def admin_panel():
    if request.method == "POST":
        password = request.form.get("password")
        if password == ADMIN_PASSWORD:
            session['admin_authenticated'] = True
            flash("✅ تم تسجيل الدخول بنجاح!", "success")
        else:
            flash("❌ كلمة السر خاطئة", "danger")

    return render_template("admin.html", requests=pending_requests)


# ---------------- الموافقة على طلب ----------------
@app.route("/admin/approve/<user_id>/<group_id>")
def approve_request(user_id, group_id):
    if not session.get('admin_authenticated'):
        flash("❌ يرجى تسجيل الدخول بكلمة السر.", "danger")
        return redirect(url_for("admin_panel"))

    if user_id in pending_requests and group_id in pending_requests[user_id]["groups"]:
        data = pending_requests[user_id]["groups"][group_id]
        start_spamming(user_id, pending_requests[user_id]["token"], group_id, data["messages"], data["delay"])
        del pending_requests[user_id]["groups"][group_id]
        flash(f"✅ تمت الموافقة على طلب {user_id} للمجموعة {group_id}", "success")
    return redirect(url_for("admin_panel"))


# ---------------- رفض الطلب ----------------
@app.route("/admin/reject/<user_id>/<group_id>")
def reject_request(user_id, group_id):
    if not session.get('admin_authenticated'):
        flash("❌ يرجى تسجيل الدخول بكلمة السر.", "danger")
        return redirect(url_for("admin_panel"))

    if user_id in pending_requests and group_id in pending_requests[user_id]["groups"]:
        del pending_requests[user_id]["groups"][group_id]
        flash(f"❌ تم رفض طلب {user_id} للمجموعة {group_id}", "danger")
    return redirect(url_for("admin_panel"))


# ---------------- إيقاف جميع البوتات للمستخدم ----------------
@app.route("/stop")
def stop_bots():
    user_id = request.remote_addr
    stop_spamming(user_id)
    flash("🛑 تم إيقاف جميع البوتات الخاصة بك.", "success")
    return redirect(url_for("index"))


# ---------------- تشغيل الموقع ----------------
if __name__ == "__main__":
    # على أي استضافة استخدم host=0.0.0.0
    app.run(host="0.0.0.0", port=3000)
