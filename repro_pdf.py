
import re
from PyPDF2 import PdfReader

def test_extraction(file_path):
    try:
        reader = PdfReader(file_path)
        full_text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                full_text += page_text + "\n"

        print("--- Extracted Text ---")
        print(full_text)
        print("----------------------")

        if not full_text.strip():
            print("No text extracted.")
            return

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

        print("--- Parsed Data ---")
        import json
        print(json.dumps(parsed, indent=2))
        print("-------------------")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_extraction('test_claim.pdf')
