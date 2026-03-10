"""Update fonts across all templates to Nike-style fonts"""

files = [
    'templates/login.html',
    'templates/dashboard.html',
    'templates/analytics.html'
]

old_font_import = "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap"
new_font_import = "https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:ital,opsz,wght@0,9..40,100..1000;1,9..40,100..1000&display=swap"

old_font_family = "'Inter', -apple-system, sans-serif"
new_font_family = "'DM Sans', -apple-system, sans-serif"

heading_css = """
        h1, h2, h3, .page-title, .modal-title, .stat-value, .table-header,
        .login-title, .logo, .analytics-stat-value, .page-header,
        .btn-primary, .btn-outline-sm, .btn-logout, .nav-link,
        .stat-label, .form-label, .card-label, .top-banner {
            font-family: 'Bebas Neue', 'Impact', sans-serif;
        }

        .logo {
            font-family: 'Bebas Neue', 'Impact', sans-serif;
            font-style: normal;
            letter-spacing: 2px;
        }

        .page-title {
            font-family: 'Bebas Neue', 'Impact', sans-serif;
            font-size: 42px;
            letter-spacing: 1px;
        }

        .stat-value {
            font-family: 'Bebas Neue', 'Impact', sans-serif;
            font-size: 56px;
        }

        .btn-primary {
            font-family: 'Bebas Neue', 'Impact', sans-serif;
            font-size: 16px;
            letter-spacing: 2px;
        }

        .nav-link {
            font-family: 'Bebas Neue', 'Impact', sans-serif;
            font-size: 16px;
            letter-spacing: 2px;
        }
"""

for fpath in files:
    with open(fpath, 'r', encoding='utf-8') as f:
        c = f.read()

    c = c.replace(old_font_import, new_font_import)
    c = c.replace(old_font_family, new_font_family)

    # Add heading font rules before the closing </style> tag
    if 'Bebas Neue' not in c.split('</style>')[0].split('<style>')[1] if '<style>' in c else True:
        c = c.replace('</style>', heading_css + '    </style>')

    with open(fpath, 'w', encoding='utf-8') as f:
        f.write(c)
    print('Updated:', fpath)

print('All fonts updated!')
