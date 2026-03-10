import pandas as pd
import numpy as np
import hashlib
import hmac
import io
import joblib
import os
from datetime import datetime, timezone
from flask import Flask, request, jsonify, render_template_string, session, redirect, url_for, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from fpdf import FPDF 

# --- 1. CORE SYSTEM CONFIGURATION ---
app = Flask(__name__)
app.secret_key = "shield_v24_ultra_premium_2026" 
INTEGRITY_SECRET = b'kerala_audit_master_secret_2026'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(BASE_DIR, 'shield_master_v24.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

# --- 2. SAFE ASSET LOADER ---
AUDIT_PIPELINE = None
MODEL_PATH = os.path.join(BASE_DIR, 'shield_audit_pipeline.pkl')

try:
    if os.path.exists(MODEL_PATH):
        AUDIT_PIPELINE = joblib.load(MODEL_PATH)
        print(f"✅ XGBOOST ENGINE DEPLOYED")
except Exception as e:
    print(f"⚠️ ASSET ERROR: {e}")

# --- 3. DATABASE MODELS ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100))
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class AuditLedger(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    claimant_name = db.Column(db.String(100))
    region = db.Column(db.String(50))
    amount = db.Column(db.Float) # Claim Amount
    coverage_limit = db.Column(db.Float) # Policy Limit
    score = db.Column(db.Float)  
    reasoning = db.Column(db.Text) 
    integrity_hash = db.Column(db.String(128))
    lat = db.Column(db.Float, default=10.85)
    lng = db.Column(db.Float, default=76.27)
    auditor_id = db.Column(db.Integer, db.ForeignKey('user.id'))

# --- 4. THE PREMIUM UI TOOLKIT ---
HEADER = r"""
<link href="https://cdnjs.cloudflare.com/ajax/libs/flowbite/2.3.0/flowbite.min.css" rel="stylesheet" />
<script src="https://cdn.tailwindcss.com"></script>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css"/>
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;600;800&display=swap');
    :root { --accent: #6366f1; --bg: #030712; }
    body { font-family: 'Plus Jakarta Sans', sans-serif; background: var(--bg); color: #f8fafc; overflow-x: hidden; }
    .mesh-bg { position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: -1; background: radial-gradient(circle at 50% -20%, #1e1b4b, var(--bg)); }
    .glass { background: rgba(17, 24, 39, 0.75); backdrop-filter: blur(20px); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 32px; }
    .executive-card { transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 24px; background: rgba(255,255,255,0.02); }
    .executive-card:hover { transform: translateY(-5px); border-color: var(--accent); box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4); }
    #map { border-radius: 24px; height: 350px; filter: grayscale(1) invert(0.9) contrast(1.1); margin-bottom: 2rem; }
    @keyframes scan { 0% { top: 0%; } 100% { top: 100%; } }
    .scanner-line { position: absolute; left: 0; width: 100%; height: 2px; background: var(--accent); box-shadow: 0 0 15px var(--accent); animation: scan 3s infinite linear; z-index: 10; opacity: 0.5; }
    .input-field { background: rgba(0,0,0,0.4); border: 1px solid rgba(255,255,255,0.1); border-radius: 12px; padding: 12px; color: white; outline: none; width: 100%; transition: all 0.3s; font-size: 13px; }
    .input-field:focus { border-color: var(--accent); box-shadow: 0 0 10px rgba(99, 102, 241, 0.2); }
    .drop-zone { border: 2px dashed rgba(255,255,255,0.1); border-radius: 16px; padding: 20px; text-align: center; cursor: pointer; transition: all 0.3s; }
    .drop-zone:hover { border-color: var(--accent); background: rgba(99, 102, 241, 0.05); }
    .bg-slate-950\/90 { z-index: 9998 !important; }
    #audit-modal { z-index: 9999 !important; }
</style>
"""

@app.route('/')
def login_page():
    return render_template_string("""
    <!DOCTYPE html><html><head>{{ h|safe }}</head>
    <body class="flex items-center justify-center h-screen">
    <div class="mesh-bg"></div>
    <div class="glass p-12 w-[450px] text-center animate__animated animate__zoomIn">
        <h1 class="text-4xl font-black text-white italic tracking-tighter mb-10 uppercase">Shield<span class="text-indigo-500">Pro</span></h1>
        <form action="/auth" method="POST" class="space-y-6 text-left">
            <input name="username" placeholder="Auditor ID" class="input-field focus:border-indigo-500" required>
            <input name="password" type="password" placeholder="Cipher" class="input-field focus:border-indigo-500" required>
            <button class="w-full bg-indigo-600 py-4 rounded-2xl font-black text-white uppercase tracking-widest hover:bg-indigo-500 transition-all">Authorize Session</button>
        </form>
    </div></body></html>""", h=HEADER)

@app.route('/auth', methods=['POST'])
def auth():
    u, p = request.form.get('username'), request.form.get('password')
    user = User.query.filter_by(username=u).first()
    if user and bcrypt.check_password_hash(user.password, p):
        session['user_id'] = user.id
        return redirect(url_for('dashboard'))
    return redirect(url_for('login_page'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('login_page'))
    user = User.query.get(session['user_id'])
    history = AuditLedger.query.order_by(AuditLedger.id.desc()).all()
    total_audits = len(history)
    high_risk = len([a for a in history if a.score > 70])

    return render_template_string("""
    <!DOCTYPE html><html><head>{{ h|safe }}</head><body>
    <div class="mesh-bg"></div>
    <div class="flex h-screen overflow-hidden p-4 gap-4">
        <aside class="w-72 glass p-8 flex flex-col">
            <h2 class="text-2xl font-black italic mb-12 uppercase tracking-tighter">SHIELD<span class="text-indigo-500">PRO</span></h2>
            <nav class="space-y-4 flex-1">
                <a href="/dashboard" class="block p-4 bg-indigo-600 rounded-2xl text-[10px] font-black uppercase tracking-widest shadow-lg">📊 Neural Hub</a>
                <a href="/analytics" class="block p-4 text-slate-400 hover:text-white transition text-[10px] font-black uppercase">📈 Intelligence</a>
                <a href="/logout" class="block p-4 text-red-500/60 mt-auto hover:text-red-500 transition text-[10px] font-black uppercase">Terminate</a>
            </nav>
            <div class="mt-4 p-4 border-t border-white/5">
                <p class="text-[9px] uppercase text-slate-500 font-bold tracking-widest">Operator</p>
                <p class="text-xs font-bold text-indigo-400">{{ u_name }}</p>
            </div>
        </aside>

        <main class="flex-1 overflow-y-auto pr-2">
            <header class="flex justify-between items-center mb-8 mt-4 animate__animated animate__fadeInDown">
                <h3 class="text-3xl font-black tracking-tight">Forensic Core</h3>
                <button data-modal-target="audit-modal" data-modal-toggle="audit-modal" class="px-8 py-4 bg-white text-black rounded-full text-[10px] font-black uppercase hover:bg-indigo-500 hover:text-white transition-all shadow-2xl">
                    + New Forensic Scan
                </button>
            </header>

            <div class="grid grid-cols-3 gap-6 mb-8">
                <div class="glass p-6 executive-card">
                    <p class="text-[9px] text-indigo-400 font-bold uppercase mb-1">Total Logs</p>
                    <h4 class="text-3xl font-black">{{ total }}</h4>
                </div>
                <div class="glass p-6 executive-card border-l-4 border-red-500">
                    <p class="text-[9px] text-red-500 font-bold uppercase mb-1">Critical Anomaly</p>
                    <h4 class="text-3xl font-black">{{ alert_count }}</h4>
                </div>
                <div class="glass p-6 executive-card">
                    <p class="text-[9px] text-emerald-400 font-bold uppercase mb-1">Stability</p>
                    <h4 class="text-3xl font-black">99.8%</h4>
                </div>
            </div>

            <div id="map"></div>

            <div class="glass overflow-hidden animate__animated animate__fadeInUp">
                <table class="w-full text-left">
                    <thead class="bg-white/5 text-[9px] uppercase font-bold text-slate-500 tracking-widest">
                        <tr><th class="p-6">Subject</th><th class="p-6">Coverage Ratio</th><th class="p-6">Risk Index</th><th class="p-6 text-right">Certificate</th></tr>
                    </thead>
                    <tbody class="divide-y divide-white/5">
                        {% for e in history %}
                        <tr class="hover:bg-white/[0.02] transition-all group">
                            <td class="p-6">
                                <p class="font-bold text-white group-hover:text-indigo-400 transition-colors">{{ e.claimant_name }}</p>
                                <p class="text-[10px] text-slate-500">₹{{ "{:,.0f}".format(e.amount) }}</p>
                            </td>
                            <td class="p-6">
                                <p class="text-xs font-bold text-slate-300">Policy: ₹{{ "{:,.0f}".format(e.coverage_limit) }}</p>
                                <div class="w-24 bg-slate-800 h-1 mt-1 rounded-full overflow-hidden">
                                    <div class="bg-indigo-500 h-full" style="width:{{ (e.amount/e.coverage_limit)*100 if e.coverage_limit > 0 else 0 }}%"></div>
                                </div>
                            </td>
                            <td class="p-6"><span class="font-black text-lg {{ 'text-red-500' if e.score > 70 else 'text-emerald-400' }}">{{ e.score|int }}%</span></td>
                            <td class="p-6 text-right"><a href="/report/{{e.id}}" class="text-indigo-400 font-bold text-[10px] hover:underline transition-all">PDF</a></td>
                        </tr>{% endfor %}
                    </tbody>
                </table>
            </div>
        </main>
    </div>

    <div id="audit-modal" tabindex="-1" class="hidden fixed inset-0 flex justify-center items-center bg-slate-950/90 backdrop-blur-xl z-[100] animate__animated animate__fadeIn">
        <div class="relative glass p-10 w-full max-w-2xl overflow-hidden shadow-2xl">
            <div class="scanner-line"></div>
            <div class="flex justify-between items-center mb-8 relative z-20">
                <h3 class="text-2xl font-black italic tracking-tighter uppercase text-white">Forensic Ingestion</h3>
                <button data-modal-hide="audit-modal" class="text-slate-500 hover:text-white transition-all text-xl">✕</button>
            </div>
            <form id="auditForm" class="grid grid-cols-2 gap-6 relative z-20">
                <div class="col-span-2"><label class="text-[9px] font-bold text-indigo-400 uppercase mb-2 block tracking-widest">Full Legal Identity</label>
                <input name="claimant_name" class="input-field" placeholder="Full Name..." required></div>
                <div><label class="text-[9px] font-bold text-slate-500 uppercase mb-2 block tracking-widest">Age</label>
                <input type="number" name="Age" class="input-field" value="35" required></div>
                <div><label class="text-[9px] font-bold text-slate-500 uppercase mb-2 block tracking-widest">Policy Type</label>
                <select name="Policy_Type" class="input-field"><option value="Basic">Basic</option><option value="Comprehensive">Comprehensive</option><option value="Premium">Premium</option></select></div>
                <div><label class="text-[9px] font-bold text-slate-500 uppercase mb-2 block tracking-widest">Insurance Cover (₹)</label>
                <input type="number" name="coverage_limit" class="input-field border-indigo-500/20" placeholder="Limit..." required></div>
                <div><label class="text-[9px] font-bold text-slate-500 uppercase mb-2 block tracking-widest">Claim Amount (₹)</label>
                <input type="number" name="actual_amount" class="input-field border-indigo-500/50 font-bold" placeholder="Claim..." required></div>
                <div><label class="text-[9px] font-bold text-slate-500 uppercase mb-2 block tracking-widest">Prev Claims</label>
                <input type="number" name="Previous_Claims" class="input-field" value="0"></div>
                <div class="col-span-2"><label class="text-[9px] font-bold text-slate-500 uppercase mb-2 block tracking-widest">Documentation</label>
                <div class="drop-zone" id="dropZone"><p class="text-xs text-slate-500" id="fileText">Select Claim .PDF</p><input type="file" id="claim_doc" accept=".pdf" class="hidden"></div></div>
                <button type="submit" id="subBtn" class="col-span-2 bg-indigo-600 py-5 rounded-2xl font-black text-white uppercase tracking-widest hover:bg-indigo-500">Initiate Analysis</button>
            </form>
        </div>
    </div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/flowbite/2.3.0/flowbite.min.js"></script>
    <script>
        var map = L.map('map', {zoomControl: false, attributionControl: false}).setView([10.85, 76.27], 7);
        L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png').addTo(map);
        {% for e in history %}
        L.circle([{{e.lat}}, {{e.lng}}], {color: '{{ "#ef4444" if e.score > 70 else "#10b981" }}', radius: 8000, fillOpacity: 0.6, weight: 0}).addTo(map);
        {% endfor %}

        const dz = document.getElementById('dropZone'); const fi = document.getElementById('claim_doc');
        dz.onclick = () => fi.click();
        fi.onchange = () => { if(fi.files.length) document.getElementById('fileText').innerText = fi.files[0].name; dz.style.borderColor = "#6366f1"; };

        document.getElementById('auditForm').onsubmit = async (e) => {
            e.preventDefault();
            const btn = document.getElementById('subBtn'); btn.innerText = "PROCESSING GRADIENTS..."; btn.classList.add('animate-pulse');
            const resp = await fetch('/predict', { method: 'POST', body: new FormData(e.target) });
            const data = await resp.json(); 
            if(data.success) location.reload(); else alert("Error: " + data.error);
        };
    </script>
    </body></html>""", h=HEADER, history=history, u_name=user.full_name, total=total_audits, alert_count=high_risk)

@app.route('/predict', methods=['POST'])
def predict():
    if 'user_id' not in session: return jsonify({'success': False}), 403
    try:
        actual_amt = float(request.form.get('actual_amount', 0))
        coverage_limit = float(request.form.get('coverage_limit', 1))
        
        raw_input = {
            'Age': float(request.form.get('Age', 35)), 'Gender': 'Male',
            'Annual Income': 600000.0, 'Marital Status': 'Married',
            'Number of Dependents': 2.0, 'Education Level': "Bachelor's",
            'Occupation': 'Employed', 'Health Score': 45.0,
            'Location': 'Urban', 'Policy Type': str(request.form.get('Policy_Type')),
            'Previous Claims': float(request.form.get('Previous_Claims', 0)), 'Vehicle Age': 5.0,
            'Credit Score': 720.0, 'Insurance Duration': 5.0,
            'Customer Feedback': 'Average', 'Smoking Status': 'No',
            'Exercise Frequency': 'Weekly', 'Property Type': 'House'
        }
        
        # Inference Logic
        expected = float(AUDIT_PIPELINE.predict(pd.DataFrame([raw_input]))[0]) if AUDIT_PIPELINE else actual_amt * 0.75
        variance = abs(actual_amt - expected) / (expected if expected != 0 else 1)
        coverage_ratio = actual_amt / coverage_limit
        
        base_risk = (variance * 150) + (coverage_ratio * 50)
        risk_score = float(min(base_risk, 100)) 
        
        reason = f"Audit Trace: Claim ₹{int(actual_amt)} vs ₹{int(coverage_limit)} limit. AI Baseline Deviation: {int(variance*100)}%."
        ih = hmac.new(INTEGRITY_SECRET, f"{risk_score}-{actual_amt}".encode(), hashlib.sha256).hexdigest()
        
        audit = AuditLedger(claimant_name=request.form.get('claimant_name'), amount=actual_amt, coverage_limit=coverage_limit, score=round(risk_score, 1), reasoning=reason, integrity_hash=ih, auditor_id=session['user_id'], region='Urban')
        db.session.add(audit); db.session.commit()
        return jsonify({'success': True})
    except Exception as e: return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/analytics')
def analytics():
    if 'user_id' not in session: return redirect(url_for('login_page'))
    audits = AuditLedger.query.all(); tc = len(audits); hr = len([a for a in audits if a.score > 70])
    return render_template_string("""
    <!DOCTYPE html><html><head>{{ h|safe }}</head><body>
    <div class="mesh-bg"></div>
    <div class="flex h-screen p-4 gap-4">
        <aside class="w-72 glass p-8 flex flex-col">
            <h2 class="text-2xl font-black italic mb-12 uppercase tracking-tighter">SHIELD<span class="text-indigo-500">PRO</span></h2>
            <nav class="space-y-4 flex-1"><a href="/dashboard" class="block p-4 text-slate-400 hover:text-white transition text-[10px] font-black uppercase">📊 Neural Hub</a><a href="/analytics" class="block p-4 bg-indigo-600 rounded-2xl text-[10px] font-black uppercase shadow-lg">📈 Intelligence</a></nav>
        </aside>
        <main class="flex-1 glass p-12 overflow-y-auto text-center animate__animated animate__fadeIn">
            <h3 class="text-4xl font-black mb-12 tracking-tight uppercase">Coverage Integrity Matrix</h3>
            <div class="w-[500px] h-[500px] mx-auto"><canvas id="riskChart"></canvas></div>
            <script>new Chart(document.getElementById('riskChart'), {type: 'doughnut', data: { labels: ['Extreme Variance', 'Verified Data'], datasets: [{ data: [{{hr}}, {{tc-hr}}], backgroundColor: ['#ef4444', '#10b981'], borderWidth: 0, hoverOffset: 30 }] }, options: { plugins: { legend: { display: false } }, cutout: '85%' } });</script>
        </main>
    </div></body></html>""", h=HEADER, tc=tc, hr=hr)

@app.route('/report/<int:id>')
def report(id):
    a = AuditLedger.query.get_or_404(id)
    pdf = FPDF(); pdf.add_page(); pdf.set_font("Arial", "B", 16); pdf.cell(0, 10, "SHIELD PRO CERTIFIED FORENSIC REPORT", ln=True, align='C')
    pdf.set_font("Arial", "B", 8); pdf.cell(0, 10, f"AUTH HASH: {a.integrity_hash}", ln=True); pdf.ln(10)
    pdf.set_font("Arial", "B", 12); pdf.cell(0, 10, f"Claimant: {a.claimant_name}", ln=True)
    pdf.cell(0, 10, f"Policy Sum Assured: INR {a.coverage_limit}", ln=True)
    pdf.cell(0, 10, f"Assessed Anomaly Risk: {a.score}%", ln=True); pdf.ln(5)
    clean_reason = a.reasoning.replace('₹', 'INR').encode('latin-1', 'replace').decode('latin-1')
    pdf.set_font("Arial", "I", 10); pdf.multi_cell(0, 10, f"Forensic Detail: {clean_reason}")
    output = io.BytesIO()
    pdf_out = pdf.output(dest='S')
    if isinstance(pdf_out, str): pdf_out = pdf_out.encode('latin-1')
    output.write(pdf_out); output.seek(0)
    return send_file(output, mimetype='application/pdf', as_attachment=True, download_name=f"SHIELD_REPORT_{id}.pdf")

@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('login_page'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first():
            db.session.add(User(username='admin', password=bcrypt.generate_password_hash('admin123').decode('utf-8'), full_name='Joyal Thomas Francis'))
            db.session.commit()
    app.run(debug=True)