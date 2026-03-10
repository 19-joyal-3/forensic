import pandas as pd
import numpy as np
import hashlib
import hmac
import io
import os
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string, session, redirect, make_response, flash, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt 
import xgboost as xgb

# --- PDF ENGINE COMPATIBILITY ---
try:
    from fpdf import FPDF
except ImportError:
    import fpdf
    FPDF = fpdf.FPDF

# --- 1. SYSTEM CONFIGURATION ---
app = Flask(__name__)
app.secret_key = "shield_v32_enterprise_final" 
INTEGRITY_SECRET = b'kerala_audit_key_2026'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shield_v32_master.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

# --- 2. DATABASE MODELS ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AuditLedger(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    claimant_name = db.Column(db.String(100))
    region = db.Column(db.String(50))
    amount = db.Column(db.Float)          
    coverage_limit = db.Column(db.Float)   
    score = db.Column(db.Float) 
    integrity_hash = db.Column(db.String(128))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

# --- 3. AI ENGINE & GEO DATA ---
KERALA_COORDS = {
    'Trivandrum': [8.5241, 76.9366], 'Kochi': [9.9312, 76.2673], 'Kozhikode': [11.2588, 75.7804],
    'Munnar': [10.0889, 77.0595], 'Wayanad': [11.6854, 76.1320], 'Alappuzha': [9.4981, 76.3388], 
    'Thrissur': [10.5276, 76.2144]
}

def train_model():
    print("[SYSTEM] Calibrating Neural Audit Engine...")
    n = 500
    df = pd.DataFrame({
        'Age': np.random.randint(18, 75, n),
        'Claim': np.random.uniform(5000, 1500000, n),
        'Limit': np.random.uniform(50000, 2000000, n),
        'Days': np.random.randint(1, 500, n)
    })
    df['Fraud'] = 0
    df.loc[(df['Claim'] > df['Limit'] * 0.8), 'Fraud'] = 1
    model = xgb.XGBClassifier(eval_metric='logloss').fit(df[['Age', 'Claim', 'Limit', 'Days']], df['Fraud'])
    return model

MODEL = train_model()

# --- 4. UI STYLING ---
HEADER = """
<script src="https://cdn.tailwindcss.com"></script>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;500;800&display=swap" rel="stylesheet">
<style>
    body { background: #020617; color: #f8fafc; font-family: 'Plus Jakarta Sans', sans-serif; overflow-x: hidden; }
    .glass { background: rgba(15, 23, 42, 0.7); backdrop-filter: blur(20px); border: 1px solid rgba(255,255,255,0.08); border-radius: 2rem; }
    input, select { background: rgba(2, 6, 23, 0.5) !important; border: 1px solid #1e293b !important; color: white !important; }
    #map { height: 320px; width: 100%; border-radius: 1.5rem; border: 1px solid #1e293b; z-index: 10; }
    @keyframes gradient { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
    .animate-bg { background: linear-gradient(-45deg, #020617, #0f172a, #1e1b4b, #020617); background-size: 400% 400%; animation: gradient 15s ease infinite; }
</style>
"""

# --- 5. AUTHENTICATION UI ---
AUTH_HTML = f"<!DOCTYPE html><html><head>{HEADER}</head>" + """
<body class="animate-bg flex items-center justify-center h-screen relative">
    <div class="glass p-10 w-[450px] text-center shadow-2xl border-t border-indigo-500/30">
        <h1 class="text-4xl font-black tracking-tighter italic mb-6">SHIELD<span class="text-indigo-500">PRO</span></h1>
        
        <div class="flex justify-center gap-6 mb-8 text-xs font-bold tracking-widest">
            <button onclick="toggleAuth('login')" id="l-btn" class="text-indigo-400 border-b-2 border-indigo-500 pb-1">LOGIN</button>
            <button onclick="toggleAuth('reg')" id="r-btn" class="text-slate-500 pb-1">REGISTER</button>
        </div>

        {% with messages = get_flashed_messages() %}{% if messages %}{% for m in messages %}
        <div class="bg-red-500/10 text-red-400 text-[10px] py-2 rounded-lg mb-4 uppercase font-bold">{{ m }}</div>
        {% endfor %}{% endif %}{% endwith %}

        <form id="login-form" method="POST" action="/login" class="space-y-4">
            <input name="u" placeholder="admin or username" class="w-full p-4 rounded-2xl outline-none text-sm" required>
            <input name="p" type="password" placeholder="••••••••" class="w-full p-4 rounded-2xl outline-none text-sm" required>
            <button class="w-full bg-indigo-600 p-4 rounded-2xl font-black text-white hover:bg-indigo-500 transition-all uppercase text-xs">Unlock Terminal</button>
        </form>

        <form id="reg-form" method="POST" action="/register" class="space-y-4 hidden">
            <input name="name" placeholder="Full Name" class="w-full p-3 rounded-2xl outline-none text-sm" required>
            <input name="email" type="email" placeholder="Email Address" class="w-full p-3 rounded-2xl outline-none text-sm" required>
            <input name="u" placeholder="Username" class="w-full p-3 rounded-2xl outline-none text-sm" required>
            <input name="p" type="password" placeholder="Password" class="w-full p-3 rounded-2xl outline-none text-sm" required>
            <button class="w-full bg-emerald-600 p-4 rounded-2xl font-black text-white hover:bg-emerald-500 transition-all uppercase text-xs">Create Identity</button>
        </form>
    </div>
    <script>
        function toggleAuth(mode) {
            document.getElementById('login-form').classList.toggle('hidden', mode === 'reg');
            document.getElementById('reg-form').classList.toggle('hidden', mode === 'login');
            document.getElementById('l-btn').className = mode === 'login' ? 'text-indigo-400 border-b-2 border-indigo-500 pb-1' : 'text-slate-500 pb-1';
            document.getElementById('r-btn').className = mode === 'reg' ? 'text-indigo-400 border-b-2 border-indigo-500 pb-1' : 'text-slate-500 pb-1';
        }
    </script>
</body></html>"""

# --- 6. DASHBOARD UI ---
DASHBOARD_HTML = f"<!DOCTYPE html><html><head>{HEADER}</head><body>" + """
<div class="max-w-7xl mx-auto p-8">
    <div class="flex justify-between items-center mb-8">
        <h1 class="text-3xl font-black text-indigo-500 italic tracking-tighter">SHIELD<span class="text-white">PRO</span></h1>
        <div class="flex items-center gap-4 bg-slate-900/50 p-2 px-4 rounded-2xl border border-slate-800">
            <div class="text-right"><p class="text-[9px] text-slate-500 font-bold uppercase">Auditor</p>
            <p class="text-xs font-bold text-indigo-400">{{ session['user_name'] }}</p></div>
            <a href="/logout" class="bg-red-500/10 text-red-500 p-2 px-4 rounded-xl text-[10px] font-bold border border-red-500/20">LOGOUT</a>
        </div>
    </div>

    <div class="grid grid-cols-12 gap-8">
        <div class="col-span-4 space-y-6">
            <div class="glass p-4"><div id="map"></div></div>
            <div class="glass p-8">
                <h3 class="text-indigo-400 font-bold mb-6 text-xs uppercase tracking-widest">Execute AI Audit</h3>
                <div class="space-y-4">
                    <input id="CName" placeholder="Claimant Name" class="w-full p-4 rounded-xl outline-none">
                    <div class="grid grid-cols-2 gap-4">
                        <div class="space-y-1">
                            <label class="text-[9px] text-slate-500 ml-2 uppercase">Insurance Limit</label>
                            <input id="CovLimit" type="number" value="1000000" class="w-full p-3 rounded-xl font-bold text-indigo-400">
                        </div>
                        <div class="space-y-1">
                            <label class="text-[9px] text-slate-500 ml-2 uppercase">Claim Amount</label>
                            <input id="Amount" type="number" placeholder="Enter Amount" class="w-full p-3 rounded-xl">
                        </div>
                    </div>
                    <select id="RegionSelect" onchange="updateMapFocus()" class="w-full p-4 rounded-xl outline-none">
                        {% for r in coords.keys() %}<option value="{{r}}">{{r}}</option>{% endfor %}
                    </select>
                    <button onclick="runAudit()" class="w-full bg-indigo-600 py-4 rounded-xl font-black shadow-lg">EXECUTE SCAN</button>
                </div>
            </div>
            
            <div class="glass p-8">
                <h3 class="text-indigo-400 font-bold mb-4 text-xs uppercase tracking-widest">Hash Generator</h3>
                <input id="hashText" placeholder="Enter text to hash..." class="w-full p-3 rounded-xl text-xs mb-3">
                <button onclick="genHash()" class="w-full bg-slate-800 p-2 rounded-xl text-[10px] font-bold uppercase">Generate HMAC Signature</button>
                <div id="hashResult" class="mt-3 p-3 bg-black/50 rounded-xl text-[9px] font-mono break-all text-indigo-300 hidden"></div>
            </div>
        </div>

        <div class="col-span-8 glass p-8 overflow-hidden flex flex-col">
            <h3 class="text-indigo-400 font-bold mb-6 text-xs uppercase tracking-widest text-center">Audit Command Ledger</h3>
            <div class="overflow-y-auto flex-1">
                <table class="w-full text-left text-xs">
                    <thead class="text-slate-500 border-b border-slate-800 sticky top-0 bg-[#0d1117] z-20">
                        <tr><th class="pb-4">District</th><th>Claimant</th><th>Risk Score</th><th>Action</th></tr>
                    </thead>
                    <tbody class="divide-y divide-slate-800">
                        {% for h in history %}
                        <tr class="hover:bg-white/5 transition-colors">
                            <td class="py-4 text-indigo-400 font-bold cursor-pointer" onclick="focusDistrict('{{h.region}}')">📍 {{ h.region }}</td>
                            <td class="font-bold">{{ h.claimant_name }}</td>
                            <td class="{{ 'text-red-400' if h.score > 70 else 'text-emerald-400' }} font-bold">{{ h.score }}%</td>
                            <td><a href="/report/{{h.id}}" target="_blank" class="text-indigo-400 font-bold hover:underline">CERTIFICATE</a></td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
<script>
    const keralaCoords = {{ coords|tojson }};
    let map = L.map('map', { zoomControl: false }).setView([10.5, 76.5], 7);
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png').addTo(map);
    let currentMarker = null;

    function focusDistrict(name) {
        const coord = keralaCoords[name];
        if (currentMarker) map.removeLayer(currentMarker);
        map.flyTo(coord, 11);
        currentMarker = L.marker(coord).addTo(map);
    }

    function updateMapFocus() { focusDistrict(document.getElementById('RegionSelect').value); }

    async function runAudit() {
        const d = { name: document.getElementById('CName').value, amt: parseFloat(document.getElementById('Amount').value), cov: parseFloat(document.getElementById('CovLimit').value), reg: document.getElementById('RegionSelect').value };
        await fetch('/predict', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(d) });
        location.reload();
    }

    async function genHash() {
        const text = document.getElementById('hashText').value;
        const res = await fetch('/generate_hash', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({text}) });
        const data = await res.json();
        document.getElementById('hashResult').innerText = data.hash;
        document.getElementById('hashResult').classList.remove('hidden');
    }
</script></body></html>"""

# --- 7. SERVER ROUTES ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        u, p = request.form.get('u'), request.form.get('p')
        # Admin Bypass
        if u == "admin" and p == "admin123":
            session.update({'user_id': 0, 'user_name': "Master Admin"})
            return redirect('/')
        
        user = User.query.filter_by(username=u).first()
        if user and bcrypt.check_password_hash(user.password, p):
            session.update({'user_id': user.id, 'user_name': user.full_name})
            return redirect('/')
        flash("Unauthorized Access")
    return render_template_string(AUTH_HTML)

@app.route('/register', methods=['POST'])
def register():
    name, email, u, p = request.form.get('name'), request.form.get('email'), request.form.get('u'), request.form.get('p')
    if User.query.filter((User.username == u) | (User.email == email)).first():
        flash("User Exists")
        return redirect('/login')
    hashed = bcrypt.generate_password_hash(p).decode('utf-8')
    db.session.add(User(full_name=name, email=email, username=u, password=hashed, age=25))
    db.session.commit()
    flash("Success! Please Login")
    return redirect('/login')

@app.route('/')
def dashboard():
    if 'user_id' not in session: return redirect('/login')
    h = AuditLedger.query.filter_by(user_id=session['user_id']).order_by(AuditLedger.timestamp.desc()).all()
    return render_template_string(DASHBOARD_HTML, history=h, coords=KERALA_COORDS)

@app.route('/generate_hash', methods=['POST'])
def generate_hash():
    data = request.json.get('text', '')
    res = hmac.new(INTEGRITY_SECRET, data.encode(), hashlib.sha256).hexdigest()
    return jsonify({'hash': res})

@app.route('/predict', methods=['POST'])
def predict():
    if 'user_id' not in session: return jsonify({'error': '401'}), 401
    d = request.json
    input_df = pd.DataFrame([[35, d['amt'], d['cov'], 100]], columns=['Age', 'Claim', 'Limit', 'Days'])
    score = round(float(MODEL.predict_proba(input_df)[:, 1][0]) * 100, 1)
    integrity = hmac.new(INTEGRITY_SECRET, f"{d['name']}-{score}".encode(), hashlib.sha256).hexdigest()
    db.session.add(AuditLedger(claimant_name=d['name'], amount=d['amt'], coverage_limit=d['cov'], region=d['reg'], score=score, integrity_hash=integrity, user_id=session['user_id']))
    db.session.commit()
    return jsonify({'ok': True})



@app.route('/report/<int:id>')
def report(id):
    audit = AuditLedger.query.get_or_404(id)
    if audit.user_id != session.get('user_id') and session.get('user_id') != 0: return "Denied", 403
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 20); pdf.set_text_color(63, 81, 181)
        pdf.cell(0, 15, "SHIELD PRO AUDIT CERTIFICATE", ln=True, align='C')
        pdf.set_font("Arial", '', 10); pdf.set_text_color(0, 0, 0); pdf.ln(10)
        pdf.cell(0, 8, f"Claimant: {audit.claimant_name}", ln=True)
        pdf.cell(0, 8, f"District: {audit.region}", ln=True)
        pdf.cell(0, 8, f"Risk Score: {audit.score}%", ln=True)
        pdf.ln(10); pdf.set_font("Courier", 'I', 8)
        pdf.multi_cell(0, 5, f"VERIFICATION HASH: {audit.integrity_hash}")
        
        raw_output = pdf.output(dest='S')
        pdf_bytes = bytes(raw_output) if isinstance(raw_output, (bytes, bytearray)) else raw_output.encode('latin-1')
        response = make_response(pdf_bytes)
        response.headers.set('Content-Type', 'application/pdf')
        response.headers.set('Content-Disposition', 'inline', filename=f'Report_{id}.pdf')
        return response
    except Exception as e: return f"Error: {str(e)}"

@app.route('/logout')
def logout():
    session.clear(); return redirect('/login')

if __name__ == '__main__':
    with app.app_context(): db.create_all()
    app.run(port=5001, debug=True)