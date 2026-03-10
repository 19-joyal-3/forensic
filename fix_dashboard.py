"""Fix dashboard.html: move file input outside drop zone to prevent click bubbling"""
import re

with open('templates/dashboard.html', 'r', encoding='utf-8') as f:
    c = f.read()

# Fix 1: Move <input type="file"> from INSIDE the drop zone to BEFORE it
# and add inline onchange handler
old = '<input type="file" id="pdfInput" accept=".pdf" class="hidden">'
if old in c:
    # Remove from inside drop zone
    c = c.replace(old, '')
    # Add before drop zone with inline onchange
    new_input = '<input type="file" id="pdfInput" accept=".pdf" class="hidden" onchange="if(this.files.length>0){uploadPDF(this.files[0])}">\n'
    c = c.replace('<div id="pdfDropZone"', new_input + '                    <div id="pdfDropZone"')
    print("Fix 1: Moved file input outside drop zone")

# Fix 2: Remove the addEventListener for change since we use inline onchange now
old_listener = """        // File input change
        pdfInput.addEventListener('change', function () {
            if (this.files.length > 0) {
                uploadPDF(this.files[0]);
            }
        });"""
new_listener = """        // File input change handled via inline onchange on the input element"""
if old_listener in c:
    c = c.replace(old_listener, new_listener)
    print("Fix 2: Removed duplicate event listener")

with open('templates/dashboard.html', 'w', encoding='utf-8') as f:
    f.write(c)

print("Done! Dashboard fixed.")
