"""Generate a sample insurance claim PDF for testing the auto-fill feature."""
from fpdf import FPDF

pdf = FPDF()
pdf.add_page()
pdf.set_font("Arial", "B", 18)
pdf.cell(0, 12, "Insurance Claim Document", ln=True, align="C")
pdf.ln(8)

pdf.set_font("Arial", "", 11)
fields = [
    ("Policy Holder Name", "Rajesh Kumar Menon"),
    ("Age", "42"),
    ("Gender", "Male"),
    ("Marital Status", "Married"),
    ("Occupation", "Self-Employed"),
    ("Education", "Master's Degree"),
    ("Annual Income", "INR 850000"),
    ("Location", "Urban"),
    ("Number of Dependents", "3"),
    ("Smoking", "No"),
    ("Health Score", "65"),
    ("Credit Score", "710"),
    ("Property Type", "Apartment"),
    ("Vehicle Age", "4"),
    ("Policy Type", "Comprehensive"),
    ("Insurance Duration", "7"),
    ("Previous Claims", "1"),
    ("Sum Assured", "INR 500000"),
    ("Claim Amount", "INR 320000"),
]

for label, value in fields:
    pdf.set_font("Arial", "B", 10)
    pdf.cell(80, 8, f"{label}:", 0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, value, ln=True)

pdf.ln(6)
pdf.set_font("Arial", "I", 9)
pdf.cell(0, 8, "This document is generated for testing ShieldPro forensic scan.", ln=True)

pdf.output("sample_insurance_claim.pdf")
print("[OK] sample_insurance_claim.pdf created")
