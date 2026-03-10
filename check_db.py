from shield import create_app
from models import db, AuditLedger

app = create_app()
with app.app_context():
    try:
        audits = AuditLedger.query.all()
        print(f"Total Audits: {len(audits)}")
        for a in audits:
            print(f"ID: {a.id}, Score: {a.score}")
    except Exception as e:
        print(f"DB Error: {e}")
