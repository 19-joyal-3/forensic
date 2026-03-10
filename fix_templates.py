import os

def fix_file(path, search, replace):
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    new_content = content.replace(search, replace)
    
    if content == new_content:
        print(f"No changes made to {path}. Search string might not match exactly.")
        # Try a more flexible match
        import re
        # Match the specific broken pattern regardless of exact spacing
        pattern = re.escape(search.strip()).replace(r'\{\{', r'\{\{\s*').replace(r'\}\}', r'\s*\}\}')
        # However, here we know the exact broken string from view_file
        # Let's just try to replace the specific tail
        new_content = re.sub(r'\{\{\s*total\s*-\s*alert_count\s*\}', r'{{ total - alert_count }}', content)
        new_content = re.sub(r'\{\{\s*tc\s*-\s*hr\s*\}', r'{{ tc - hr }}', new_content)
    
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f"Fixed {path}")

fix_file(r'templates\dashboard.html', '{{ total - alert_count }', '{{ total - alert_count }}')
fix_file(r'templates\analytics.html', '{{ tc - hr }', '{{ tc - hr }}')
