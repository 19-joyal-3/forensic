"""Add animations to dashboard.html and analytics.html"""

# --- ANIMATION CSS TO INJECT ---
ANIM_CSS = """
        /* ===== ANIMATIONS ===== */
        @keyframes fadeInUp { from { opacity: 0; transform: translateY(30px); } to { opacity: 1; transform: translateY(0); } }
        @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
        @keyframes slideDown { from { opacity: 0; transform: translateY(-20px); } to { opacity: 1; transform: translateY(0); } }
        @keyframes scaleIn { from { opacity: 0; transform: scale(0.95); } to { opacity: 1; transform: scale(1); } }
        @keyframes slideInRight { from { opacity: 0; transform: translateX(30px); } to { opacity: 1; transform: translateX(0); } }
"""

# ---- DASHBOARD ----
c = open('templates/dashboard.html', 'r', encoding='utf-8').read()

# Add animation keyframes after <style> tag if not present
if '@keyframes fadeInUp' not in c:
    c = c.replace('<style>', '<style>' + ANIM_CSS)

# Add animation to top banner
c = c.replace('.top-banner {', '.top-banner { animation: slideDown 0.6s ease;')
# Navbar
c = c.replace('.navbar {', '.navbar { animation: slideDown 0.6s ease 0.1s both;')
# Logo hover
if 'logo:hover' not in c.split('.logo-text')[0]:
    c = c.replace('.logo-text {', '.logo-text { transition: transform 0.3s ease;')
# Page title
c = c.replace('.page-title {', '.page-title { animation: fadeInUp 0.7s ease 0.2s both;')
# Stat cards
c = c.replace('.stat-card {', '.stat-card { animation: fadeInUp 0.6s ease both; transition: transform 0.3s, box-shadow 0.3s;')
if '.stat-card:hover' not in c:
    c = c.replace('.stat-value {', '.stat-card:hover { transform: translateY(-4px); box-shadow: 0 12px 30px rgba(0,0,0,0.08); }\n        .stat-value {')
# New scan button hover
c = c.replace('.btn-new-scan {', '.btn-new-scan { animation: slideInRight 0.6s ease 0.3s both; transition: transform 0.2s, box-shadow 0.3s;')
if '.btn-new-scan:hover' not in c:
    c = c.replace('.btn-new-scan {', '.btn-new-scan:hover { transform: translateY(-2px); box-shadow: 0 8px 25px rgba(17,17,17,0.3); }\n        .btn-new-scan {')
# Map container
c = c.replace('.map-container {', '.map-container { animation: fadeIn 0.8s ease 0.4s both;')
# Table section
c = c.replace('.audit-section {', '.audit-section { animation: fadeInUp 0.7s ease 0.5s both;')
# Table rows
if '.table-row:hover' not in c:
    c = c.replace('.table-row {', '.table-row { transition: background 0.2s, transform 0.2s; }\n        .table-row:hover { background: #fafafa; transform: translateX(4px); }\n        .table-row-orig {')
else:
    pass
# Modal animation
c = c.replace('.modal-overlay.active {', '.modal-overlay.active { animation: fadeIn 0.3s ease;')
c = c.replace('.modal-card {', '.modal-card { animation: scaleIn 0.3s ease;')
# PDF report button
if '.btn-report:hover' not in c:
    hover_css = '.btn-report:hover { background: #111; color: #fff; transform: scale(1.05); }\n        '
    c = c.replace('.btn-report {', hover_css + '.btn-report { transition: all 0.2s;')
# Sign Out button hover
if '.btn-logout:hover' not in c:
    c = c.replace('.btn-logout {', '.btn-logout { transition: all 0.2s; }\n        .btn-logout:hover { border-color: #111; color: #111; }\n        .btn-logout-orig {')

open('templates/dashboard.html', 'w', encoding='utf-8').write(c)
print('Dashboard: animations added')


# ---- ANALYTICS ----
c = open('templates/analytics.html', 'r', encoding='utf-8').read()

if '@keyframes fadeInUp' not in c:
    c = c.replace('<style>', '<style>' + ANIM_CSS)

c = c.replace('.top-banner {', '.top-banner { animation: slideDown 0.6s ease;')
c = c.replace('.navbar {', '.navbar { animation: slideDown 0.6s ease 0.1s both;')
c = c.replace('.page-title {', '.page-title { animation: fadeInUp 0.7s ease 0.2s both;')
c = c.replace('.page-subtitle {', '.page-subtitle { animation: fadeIn 0.8s ease 0.4s both;')
c = c.replace('.analytics-card {', '.analytics-card { animation: fadeInUp 0.7s ease both; transition: transform 0.3s, box-shadow 0.3s;')
if '.analytics-card:hover' not in c:
    c = c.replace('.analytics-stat-value {', '.analytics-card:hover { transform: translateY(-4px); box-shadow: 0 12px 30px rgba(0,0,0,0.08); }\n        .analytics-stat-value {')
c = c.replace('.analytics-stat-value {', '.analytics-stat-value { animation: scaleIn 0.6s ease 0.5s both;')
# Stat rows
if '.stat-row:hover' not in c:
    c = c.replace('.stat-row {', '.stat-row { transition: transform 0.2s, background 0.2s; }\n        .stat-row:hover { transform: translateX(6px); background: #fafafa; }\n        .stat-row-orig {')

open('templates/analytics.html', 'w', encoding='utf-8').write(c)
print('Analytics: animations added')

print('All done!')
