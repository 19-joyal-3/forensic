import re
import os

def fix_jinja(filename):
    if not os.path.exists(filename):
        print(f"File {filename} not found")
        return
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace any number of } at the end of these specific expressions with exactly }}
    new_content = re.sub(r'\{\{\s*total\s*-\s*alert_count\s*\}+', r'{{ total - alert_count }}', content)
    new_content = re.sub(r'\{\{\s*tc\s*-\s*hr\s*\}+', r'{{ tc - hr }}', new_content)
    
    if content != new_content:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Fixed {filename}")
    else:
        print(f"No changes needed for {filename}")

fix_jinja('templates/dashboard.html')
fix_jinja('templates/analytics.html')
