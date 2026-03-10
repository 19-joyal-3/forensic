import io
import re
import hashlib
import hmac
import pandas as pd
from flask import request, jsonify, render_template, session, redirect, url_for, send_file, flash
from fpdf import FPDF
from PyPDF2 import PdfReader

from models import db, User, AuditLedger, bcrypt
from config import INTEGRITY_SECRET


# --- SAFE ASSET LOADER ---
AUDIT_PIPELINE = None

def load_model():
    """Load the pre-trained XGBoost pipeline if it exists."""
    global AUDIT_PIPELINE
    import os, joblib
    from config import MODEL_PATH
    try:
        if os.path.exists(MODEL_PATH):
            AUDIT_PIPELINE = joblib.load(MODEL_PATH)
            print("[OK] XGBOOST ENGINE DEPLOYED")
    except Exception as e:
        print(f"[!] ASSET ERROR: {e}")


# ==========================================
#  AUTH ROUTES
# ==========================================

def register_routes(app):
    """Register all routes on the Flask app."""

    @app.route('/')
    def login_page():
        return render_template('login.html', error=None)

    @app.route('/auth', methods=['POST'])
    def auth():
        try:
            u, p = request.form.get('username'), request.form.get('password')
            user = User.query.filter_by(username=u).first()
            if user and bcrypt.check_password_hash(user.password, p):
                session['user_id'] = user.id
                return redirect(url_for('dashboard'))
            flash('Invalid username or password.')
            return redirect(url_for('login_page'))
        except Exception as e:
            import traceback
            traceback.print_exc()
            flash(f"System Error: {str(e)}")
            return redirect(url_for('login_page'))

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if request.method == 'GET':
            return render_template('register.html')

        full_name = request.form.get('full_name', '').strip()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        if not full_name or not username or not password:
            flash('All fields are required.')
            return redirect(url_for('register'))
        if len(username) < 3:
            flash('Username must be at least 3 characters.')
            return redirect(url_for('register'))
        if len(password) < 6:
            flash('Password must be at least 6 characters.')
            return redirect(url_for('register'))
        if password != confirm:
            flash('Passwords do not match.')
            return redirect(url_for('register'))
        if User.query.filter_by(username=username).first():
            flash('Username already taken.')
            return redirect(url_for('register'))

        hashed = bcrypt.generate_password_hash(password).decode('utf-8')
        email = request.form.get('email', '').strip()
        age = request.form.get('age', 0)
        try:
            age = int(age)
        except:
            age = 0
            
        new_user = User(full_name=full_name, username=username, password=hashed, email=email, age=age)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please login.')
        return redirect(url_for('login_page'))

    # ==========================================
    #  DASHBOARD
    # ==========================================

    @app.route('/dashboard')
    def dashboard():
        if 'user_id' not in session:
            return redirect(url_for('login_page'))
        user = User.query.get(session['user_id'])
        if not user:
            session.clear()
            flash('Session expired or user not found.')
            return redirect(url_for('login_page'))
        history = AuditLedger.query.order_by(AuditLedger.id.desc()).all()
        total_audits = len(history)
        high_risk = len([a for a in history if a.score > 70])
        return render_template('dashboard.html',
                               history=history,
                               u_name=user.full_name,
                               total=total_audits,
                               alert_count=high_risk)

    # ==========================================
    #  PREDICTION API
    # ==========================================

    @app.route('/predict', methods=['POST'])
    def predict():
        if 'user_id' not in session:
            return jsonify({'success': False}), 403
        try:
            actual_amt = float(request.form.get('actual_amount', 0))
            coverage_limit = float(request.form.get('coverage_limit', 1))

            raw_input = {
                'Age': float(request.form.get('Age', 35)),
                'Gender': str(request.form.get('Gender', 'Male')),
                'Annual Income': float(request.form.get('Annual_Income', 600000)),
                'Marital Status': str(request.form.get('Marital_Status', 'Married')),
                'Number of Dependents': float(request.form.get('Dependents', 2)),
                'Education Level': str(request.form.get('Education', "Bachelor's")),
                'Occupation': str(request.form.get('Occupation', 'Employed')),
                'Health Score': float(request.form.get('Health_Score', 45)),
                'Location': str(request.form.get('Location', 'Urban')),
                'Policy Type': str(request.form.get('Policy_Type', 'Basic')),
                'Previous Claims': float(request.form.get('Previous_Claims', 0)),
                'Vehicle Age': float(request.form.get('Vehicle_Age', 5)),
                'Credit Score': float(request.form.get('Credit_Score', 720)),
                'Insurance Duration': float(request.form.get('Insurance_Duration', 5)),
                'Customer Feedback': 'Average',
                'Smoking Status': str(request.form.get('Smoking_Status', 'No')),
                'Exercise Frequency': str(request.form.get('Exercise_Frequency', 'Weekly')),
                'Property Type': str(request.form.get('Property_Type', 'House'))
            }

            # Inference Logic
            if AUDIT_PIPELINE:
                expected = float(AUDIT_PIPELINE.predict(pd.DataFrame([raw_input]))[0])
            else:
                expected = actual_amt * 0.8  # Fallback logic

            variance = abs(actual_amt - expected) / (expected if expected != 0 else 1)
            coverage_ratio = actual_amt / coverage_limit

            # Risk Weighting
            risk_score = min(((variance * 70) + (coverage_ratio * 30)), 100)
            
            # Neural Explainability
            factors = []
            if variance > 0.5: factors.append("High Baseline Deviation")
            if coverage_ratio > 0.8: factors.append("Critical Limit Proximity")
            if actual_amt > 100000: factors.append("High Velocity Transaction")
            if float(request.form.get('Credit_Score', 720)) < 600: factors.append("Low Credit Score")
            if float(request.form.get('Previous_Claims', 0)) > 3: factors.append("Frequent Prior Claims")
            if request.form.get('Smoking_Status', 'No') == 'Yes': factors.append("Smoker Risk Profile")
            if float(request.form.get('Insurance_Duration', 5)) < 2: factors.append("Short Policy Duration")
            if float(request.form.get('Health_Score', 50)) < 30: factors.append("Low Health Score")
            risk_factors = ", ".join(factors) if factors else "Normal Distribution"

            reason = f"Audit Trace: Claim INR {int(actual_amt)} vs INR {int(coverage_limit)} limit. AI Baseline Deviation: {int(variance*100)}%. Factors: {risk_factors}"
            ih = hmac.new(INTEGRITY_SECRET, f"{risk_score}-{actual_amt}".encode(), hashlib.sha256).hexdigest()

            audit = AuditLedger(
                claimant_name=request.form.get('claimant_name'),
                amount=actual_amt,
                coverage_limit=coverage_limit,
                score=round(risk_score, 1),
                reasoning=reason,
                integrity_hash=ih,
                auditor_id=session['user_id'],
                region=str(request.form.get('Location', 'Urban'))
            )
            db.session.add(audit)
            db.session.commit()
            return jsonify({'success': True, 'score': round(risk_score, 1), 'factors': risk_factors})
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500

    # ==========================================
    #  CSV EXPORT
    # ==========================================

    @app.route('/export-csv')
    def export_csv():
        if 'user_id' not in session:
            return redirect(url_for('login_page'))
        
        audits = AuditLedger.query.all()
        output = io.StringIO()
        writer = pd.DataFrame([{
            'ID': a.id,
            'Claimant': a.claimant_name,
            'Amount': a.amount,
            'Limit': a.coverage_limit,
            'Risk Score': a.score,
            'Reasoning': a.reasoning,
            'Hash': a.integrity_hash
        } for a in audits])
        
        csv_data = writer.to_csv(index=False)
        return send_file(
            io.BytesIO(csv_data.encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name='shield_audit_export.csv'
        )

    # ==========================================
    #  PDF UPLOAD & EXTRACTION
    # ==========================================

    @app.route('/upload-pdf', methods=['POST'])
    def upload_pdf():
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Unauthorized'}), 403

        if 'pdf_file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400

        file = request.files['pdf_file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400

        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'success': False, 'error': 'Only PDF files are accepted'}), 400

        try:
            reader = PdfReader(file.stream)
            full_text = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"

            if not full_text.strip():
                return jsonify({'success': False, 'error': 'Could not extract text from PDF. It may be scanned/image-based.'}), 400

            # --- Parse fields using regex ---
            parsed = {}

            # Claimant Name
            name_match = re.search(
                r'(?:Name|Claimant|Insured|Policy\s*Holder|Applicant)\s*[:\-–]\s*(.+)',
                full_text, re.IGNORECASE
            )
            if name_match:
                parsed['claimant_name'] = name_match.group(1).strip().split('\n')[0].strip()

            # Age
            age_match = re.search(
                r'(?:Age|DOB Age)\s*[:\-–]\s*(\d{1,3})',
                full_text, re.IGNORECASE
            )
            if age_match:
                parsed['Age'] = age_match.group(1)

            # Gender
            gender_match = re.search(
                r'(?:Gender|Sex)\s*[:\-–]\s*(Male|Female|M|F)',
                full_text, re.IGNORECASE
            )
            if gender_match:
                raw_g = gender_match.group(1).strip().lower()
                parsed['Gender'] = 'Female' if raw_g in ['female', 'f'] else 'Male'

            # Marital Status
            marital_match = re.search(
                r'(?:Marital\s*Status|Marriage\s*Status)\s*[:\-–]\s*(Married|Single|Divorced|Widowed)',
                full_text, re.IGNORECASE
            )
            if marital_match:
                parsed['Marital_Status'] = marital_match.group(1).strip().capitalize()

            # Income
            income_match = re.search(
                r'(?:Annual\s*Income|Income|Salary)\s*[:\-–]\s*(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d+)?)',
                full_text, re.IGNORECASE
            )
            if income_match:
                parsed['Annual_Income'] = income_match.group(1).replace(',', '')

            # Occupation
            occupation_match = re.search(
                r'(?:Occupation|Employment|Job)\s*[:\-–]\s*(.+)',
                full_text, re.IGNORECASE
            )
            if occupation_match:
                raw_occ = occupation_match.group(1).strip().split('\n')[0].strip().lower()
                if 'self' in raw_occ:
                    parsed['Occupation'] = 'Self-Employed'
                elif 'retire' in raw_occ:
                    parsed['Occupation'] = 'Retired'
                elif 'unemploy' in raw_occ:
                    parsed['Occupation'] = 'Unemployed'
                else:
                    parsed['Occupation'] = 'Employed'

            # Education
            edu_match = re.search(
                r'(?:Education|Qualification|Degree)\s*[:\-–]\s*(.+)',
                full_text, re.IGNORECASE
            )
            if edu_match:
                raw_edu = edu_match.group(1).strip().split('\n')[0].strip().lower()
                if 'phd' in raw_edu or 'doctor' in raw_edu:
                    parsed['Education'] = 'PhD'
                elif 'master' in raw_edu or 'mba' in raw_edu or 'msc' in raw_edu:
                    parsed['Education'] = "Master's"
                elif 'high school' in raw_edu or 'secondary' in raw_edu:
                    parsed['Education'] = 'High School'
                else:
                    parsed['Education'] = "Bachelor's"

            # Smoking
            smoke_match = re.search(
                r'(?:Smoking|Smoker|Tobacco)\s*[:\-–]\s*(Yes|No|Y|N)',
                full_text, re.IGNORECASE
            )
            if smoke_match:
                parsed['Smoking_Status'] = 'Yes' if smoke_match.group(1).strip().lower() in ['yes', 'y'] else 'No'

            # Location
            loc_match = re.search(
                r'(?:Location|Area|Region|Zone)\s*[:\-–]\s*(Urban|Rural|Semi[\s-]*Urban)',
                full_text, re.IGNORECASE
            )
            if loc_match:
                raw_loc = loc_match.group(1).strip().lower()
                if 'semi' in raw_loc:
                    parsed['Location'] = 'Semi-Urban'
                elif 'rural' in raw_loc:
                    parsed['Location'] = 'Rural'
                else:
                    parsed['Location'] = 'Urban'

            # Property Type
            prop_match = re.search(
                r'(?:Property\s*Type|Dwelling|Residence\s*Type)\s*[:\-–]\s*(House|Apartment|Condo|Flat|Villa)',
                full_text, re.IGNORECASE
            )
            if prop_match:
                raw_prop = prop_match.group(1).strip().lower()
                if 'apart' in raw_prop or 'flat' in raw_prop:
                    parsed['Property_Type'] = 'Apartment'
                elif 'condo' in raw_prop:
                    parsed['Property_Type'] = 'Condo'
                else:
                    parsed['Property_Type'] = 'House'

            # Vehicle Age
            veh_match = re.search(
                r'(?:Vehicle\s*Age|Car\s*Age|Vehicle\s*Year)\s*[:\-–]\s*(\d{1,3})',
                full_text, re.IGNORECASE
            )
            if veh_match:
                parsed['Vehicle_Age'] = veh_match.group(1)

            # Insurance Duration
            dur_match = re.search(
                r'(?:Insurance\s*Duration|Policy\s*Duration|Policy\s*Period|Duration)\s*[:\-–]\s*(\d{1,3})',
                full_text, re.IGNORECASE
            )
            if dur_match:
                parsed['Insurance_Duration'] = dur_match.group(1)

            # Credit Score
            credit_match = re.search(
                r'(?:Credit\s*Score|CIBIL|Credit\s*Rating)\s*[:\-–]\s*(\d{3,4})',
                full_text, re.IGNORECASE
            )
            if credit_match:
                parsed['Credit_Score'] = credit_match.group(1)

            # Dependents
            dep_match = re.search(
                r'(?:Dependents|Number\s*of\s*Dependents|Family\s*Members)\s*[:\-–]\s*(\d{1,2})',
                full_text, re.IGNORECASE
            )
            if dep_match:
                parsed['Dependents'] = dep_match.group(1)

            # Health Score
            health_match = re.search(
                r'(?:Health\s*Score|Health\s*Rating|Medical\s*Score)\s*[:\-–]\s*(\d{1,3})',
                full_text, re.IGNORECASE
            )
            if health_match:
                parsed['Health_Score'] = health_match.group(1)

            # Previous Claims
            prev_match = re.search(
                r'(?:Previous\s*Claims|Past\s*Claims|Claim\s*History|Prior\s*Claims)\s*[:\-–]\s*(\d{1,3})',
                full_text, re.IGNORECASE
            )
            if prev_match:
                parsed['Previous_Claims'] = prev_match.group(1)

            # Policy Type
            type_match = re.search(
                r'(?:Policy\s*Type|Type\s*of\s*Policy|Plan|Category)\s*[:\-–]\s*(.+)',
                full_text, re.IGNORECASE
            )
            if type_match:
                raw_type = type_match.group(1).strip().split('\n')[0].strip()
                raw_lower = raw_type.lower()
                if 'premium' in raw_lower:
                    parsed['Policy_Type'] = 'Premium'
                elif 'comprehensive' in raw_lower or 'comp' in raw_lower:
                    parsed['Policy_Type'] = 'Comprehensive'
                else:
                    parsed['Policy_Type'] = 'Basic'

            # Coverage Limit / Sum Assured
            cover_match = re.search(
                r'(?:Coverage|Sum\s*Assured|Cover\s*Amount|Insurance\s*Cover|Policy\s*Amount|Insured\s*Amount)\s*[:\-–]\s*(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d+)?)',
                full_text, re.IGNORECASE
            )
            if cover_match:
                parsed['coverage_limit'] = cover_match.group(1).replace(',', '')

            # Claim Amount
            claim_match = re.search(
                r'(?:Claim\s*Amount|Amount\s*Claimed|Claimed\s*Amount|Claim\s*Value)\s*[:\-–]\s*(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d+)?)',
                full_text, re.IGNORECASE
            )
            if claim_match:
                parsed['actual_amount'] = claim_match.group(1).replace(',', '')

            return jsonify({
                'success': True,
                'parsed': parsed,
                'extracted_text': full_text[:1000]  # Preview for debugging
            })

        except Exception as e:
            return jsonify({'success': False, 'error': f'PDF processing error: {str(e)}'}), 500

    # ==========================================
    #  PDF REPORT
    # ==========================================

    @app.route('/report/<int:id>')
    def report(id):
        a = AuditLedger.query.get_or_404(id)
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, "SHIELD PRO CERTIFIED FORENSIC REPORT", ln=True, align='C')
        pdf.ln(5)
        pdf.set_font("Arial", "", 8)
        pdf.cell(0, 10, f"AUTH HASH: {a.integrity_hash}", ln=True)
        pdf.ln(10)

        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 10, f"Claimant: {a.claimant_name}", ln=True)
        pdf.cell(0, 10, f"Policy Sum Assured: INR {a.coverage_limit}", ln=True)
        pdf.cell(0, 10, f"Assessed Anomaly Risk: {a.score}%", ln=True)
        pdf.ln(5)

        clean_reason = a.reasoning.encode('latin-1', 'replace').decode('latin-1')
        pdf.set_font("Arial", "I", 10)
        pdf.multi_cell(0, 10, f"Forensic Detail: {clean_reason}")

        pdf_bytes = pdf.output(dest='S')
        if isinstance(pdf_bytes, str):
            pdf_bytes = pdf_bytes.encode('latin-1')

        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"SHIELD_REPORT_{id}.pdf"
        )

    # ==========================================
    #  ANALYTICS
    # ==========================================

    @app.route('/analytics')
    def analytics():
        if 'user_id' not in session:
            return redirect(url_for('login_page'))
        audits = AuditLedger.query.all()
        tc = len(audits)
        hr = len([a for a in audits if a.score > 70])
        return render_template('analytics.html', tc=tc, hr=hr)

    # ==========================================
    #  LOGOUT
    # ==========================================

    @app.route('/logout')
    def logout():
        session.clear()
        return redirect(url_for('login_page'))
