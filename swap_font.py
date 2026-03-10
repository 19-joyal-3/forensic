"""Swap Lineal font to Space Mono (monospace) across all templates"""

files = [
    'templates/login.html',
    'templates/register.html',
    'templates/dashboard.html',
    'templates/analytics.html',
]

for f in files:
    c = open(f, 'r', encoding='utf-8').read()
    
    # Remove CDNFonts Lineal import
    c = c.replace('<link href="https://fonts.cdnfonts.com/css/lineal" rel="stylesheet">\n    ', '')
    c = c.replace('<link href="https://fonts.cdnfonts.com/css/lineal" rel="stylesheet">', '')
    
    # Update Google Fonts to include Space Mono instead of DM Sans only
    old_gf = 'family=DM+Sans:ital,opsz,wght@0,9..40,100..1000;1,9..40,100..1000'
    new_gf = 'family=Space+Mono:wght@400;700&family=DM+Sans:ital,opsz,wght@0,9..40,100..1000;1,9..40,100..1000'
    c = c.replace(old_gf, new_gf)
    
    # Replace Lineal font-family with Space Mono
    c = c.replace("'Lineal'", "'Space Mono'")
    c = c.replace("'Inter'", "'Space Mono'")
    
    open(f, 'w', encoding='utf-8').write(c)
    print('Updated:', f)

print('Done!')
