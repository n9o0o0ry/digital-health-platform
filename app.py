from flask import Flask, request, jsonify, send_from_directory
import json, os, hashlib
from datetime import datetime

app = Flask(__name__)

# قاعدة البيانات (ملفات JSON بسيطة)
USERS_FILE = 'users.json'
APPOINTMENTS_FILE = 'appointments.json'

def load(file):
    if not os.path.exists(file):
        return []
    with open(file, 'r') as f:
        return json.load(f)

def save(file, data):
    with open(file, 'w') as f:
        json.dump(data, f, indent=2)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ── الصفحة الرئيسية ──────────────────────────────────────────────────────────
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

# ── تسجيل مستخدم جديد ────────────────────────────────────────────────────────
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    users = load(USERS_FILE)
    
    # تحقق أن الإيميل غير مسجل مسبقاً
    if any(u['email'] == data['email'] for u in users):
        return jsonify({'success': False, 'message': 'Email already exists!'})
    
    user = {
        'id': len(users) + 1,
        'name': data['name'],
        'email': data['email'],
        'password': hash_password(data['password']),
        'role': data.get('role', 'patient')
    }
    users.append(user)
    save(USERS_FILE, users)
    return jsonify({'success': True, 'message': 'Registered successfully!'})

# ── تسجيل دخول ───────────────────────────────────────────────────────────────
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    users = load(USERS_FILE)
    
    user = next((u for u in users 
                 if u['email'] == data['email'] 
                 and u['password'] == hash_password(data['password'])), None)
    
    if user:
        return jsonify({'success': True, 
                       'user': {'id': user['id'], 
                               'name': user['name'], 
                               'role': user['role']}})
    return jsonify({'success': False, 'message': 'Invalid email or password!'})

# ── حجز موعد ─────────────────────────────────────────────────────────────────
@app.route('/api/appointments', methods=['POST'])
def book_appointment():
    data = request.json
    appointments = load(APPOINTMENTS_FILE)
    
    appointment = {
        'id': len(appointments) + 1,
        'patient_name': data['patient_name'],
        'doctor': data['doctor'],
        'date': data['date'],
        'time': data['time'],
        'reason': data['reason'],
        'status': 'Confirmed',
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M')
    }
    appointments.append(appointment)
    save(APPOINTMENTS_FILE, appointments)
    return jsonify({'success': True, 'message': 'Appointment booked!', 
                   'appointment': appointment})

# ── عرض المواعيد ──────────────────────────────────────────────────────────────
@app.route('/api/appointments', methods=['GET'])
def get_appointments():
    appointments = load(APPOINTMENTS_FILE)
    return jsonify({'success': True, 'appointments': appointments})

if __name__ == '__main__':
    print("🏥 Digital Health Platform is running!")
    print("📌 Open your browser: http://localhost:5000")
    app.run(debug=True, port=5000)