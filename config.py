import os

# --- CORE SYSTEM CONFIGURATION ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SECRET_KEY = "shield_v24_ultra_premium_2026"
INTEGRITY_SECRET = b'kerala_audit_master_secret_2026'

SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'shield_master_v24.db')}"
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Model artifact path
MODEL_PATH = os.path.join(BASE_DIR, 'shield_audit_pipeline.pkl')
