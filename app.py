from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

# --- إعداد قاعدة البيانات ---
def init_db():
    conn = sqlite3.connect('payplus.db')
    cursor = conn.cursor()
    # جدول المستخدمين
    cursor.execute('''CREATE TABLE IF NOT EXISTS users 
                      (id TEXT PRIMARY KEY, name TEXT, balance REAL, ads_watched INTEGER)''')
    # جدول السحب
    cursor.execute('''CREATE TABLE IF NOT EXISTS withdrawals 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, method TEXT, wallet TEXT, amount REAL)''')
    
    # إضافة حساب تجريبي إذا كان الجدول فارغاً
    cursor.execute("SELECT * FROM users WHERE id='7131187134'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users VALUES ('7131187134', 'Cristiano', 0.20, 1)")
    
    conn.commit()
    conn.close()

init_db()

# --- المسارات (Routes) ---

@app.route('/')
def index():
    conn = sqlite3.connect('payplus.db')
    conn.row_factory = sqlite3.Row
    user = conn.execute("SELECT * FROM users WHERE id='7131187134'").fetchone()
    conn.close()
    return render_template('index.html', user=user)

@app.route('/api/watch-ad', methods=['POST'])
def watch_ad():
    conn = sqlite3.connect('payplus.db')
    cursor = conn.cursor()
    # تحديث الرصيد (+3 دولار) وزيادة العداد
    cursor.execute("UPDATE users SET balance = balance + 3.0, ads_watched = ads_watched + 1 WHERE id='7131187134'")
    conn.commit()
    
    user = conn.execute("SELECT balance, ads_watched FROM users WHERE id='7131187134'").fetchone()
    conn.close()
    return jsonify({"success": True, "new_balance": user[0], "ads_count": user[1]})

@app.route('/api/withdraw', methods=['POST'])
def withdraw():
    method = request.form.get('method_name')
    wallet = request.form.get('wallet_address')
    amount = float(request.form.get('amount'))

    conn = sqlite3.connect('payplus.db')
    cursor = conn.cursor()
    user = cursor.execute("SELECT balance FROM users WHERE id='7131187134'").fetchone()

    if amount < 10:
        return jsonify({"success": False, "message": "الحد الأدنى للسحب هو 10 دولار!"})
    
    if user[0] < amount:
        return jsonify({"success": False, "message": "رصيدك غير كافٍ!"})

    # تنفيذ السحب
    cursor.execute("UPDATE users SET balance = balance - ? WHERE id='7131187134'", (amount,))
    cursor.execute("INSERT INTO withdrawals (method, wallet, amount) VALUES (?, ?, ?)", (method, wallet, amount))
    
    conn.commit()
    conn.close()
    return jsonify({"success": True, "message": f"تم إرسال طلب سحب {amount}$ عبر {method} بنجاح!"})

if __name__ == '__main__':
    app.run(debug=True)
