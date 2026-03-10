"""Add OceanX-style animations: scroll reveals, mouse-follow 3D tilt, parallax depth, ambient glow"""

ANIMATION_CSS = """
        /* ===== OCEANX-STYLE ANIMATIONS ===== */
        .reveal {
            opacity: 0;
            transform: translateY(60px);
            transition: opacity 0.9s cubic-bezier(0.16, 1, 0.3, 1), transform 0.9s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .reveal.visible {
            opacity: 1;
            transform: translateY(0);
        }
        .reveal-left {
            opacity: 0;
            transform: translateX(-60px);
            transition: opacity 0.9s cubic-bezier(0.16, 1, 0.3, 1), transform 0.9s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .reveal-left.visible {
            opacity: 1;
            transform: translateX(0);
        }
        .reveal-right {
            opacity: 0;
            transform: translateX(60px);
            transition: opacity 0.9s cubic-bezier(0.16, 1, 0.3, 1), transform 0.9s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .reveal-right.visible {
            opacity: 1;
            transform: translateX(0);
        }
        .reveal-scale {
            opacity: 0;
            transform: scale(0.85);
            transition: opacity 0.9s cubic-bezier(0.16, 1, 0.3, 1), transform 0.9s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .reveal-scale.visible {
            opacity: 1;
            transform: scale(1);
        }

        /* Staggered children */
        .stagger > * { transition-delay: calc(var(--i, 0) * 0.12s); }

        /* Ambient floating glow */
        .ambient-glow {
            position: fixed;
            width: 400px;
            height: 400px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(17,17,17,0.04) 0%, transparent 70%);
            pointer-events: none;
            z-index: 0;
            animation: floatGlow 8s ease-in-out infinite;
        }
        .ambient-glow-2 {
            position: fixed;
            width: 300px;
            height: 300px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(100,100,100,0.03) 0%, transparent 70%);
            pointer-events: none;
            z-index: 0;
            animation: floatGlow2 10s ease-in-out infinite;
        }
        @keyframes floatGlow {
            0%, 100% { transform: translate(-50%, -50%) translate(0, 0); }
            25% { transform: translate(-50%, -50%) translate(80px, -40px); }
            50% { transform: translate(-50%, -50%) translate(-40px, 60px); }
            75% { transform: translate(-50%, -50%) translate(60px, 40px); }
        }
        @keyframes floatGlow2 {
            0%, 100% { transform: translate(-50%, -50%) translate(0, 0); }
            33% { transform: translate(-50%, -50%) translate(-60px, 50px); }
            66% { transform: translate(-50%, -50%) translate(50px, -30px); }
        }

        /* Smooth page entrance */
        @keyframes pageEnter {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        body { animation: pageEnter 0.6s ease; }

        /* 3D tilt card */
        .tilt-card {
            transition: transform 0.4s cubic-bezier(0.03, 0.98, 0.52, 0.99), box-shadow 0.4s ease;
            transform-style: preserve-3d;
        }
        .tilt-card:hover {
            box-shadow: 0 20px 60px rgba(0,0,0,0.12);
        }

        /* Smooth parallax for content sections */
        .parallax-section {
            will-change: transform;
            transition: transform 0.1s linear;
        }
"""

ANIMATION_JS = """
    <script>
        // ===== SCROLL REVEAL =====
        (function() {
            var reveals = document.querySelectorAll('.reveal, .reveal-left, .reveal-right, .reveal-scale');
            if (!reveals.length) return;
            var observer = new IntersectionObserver(function(entries) {
                entries.forEach(function(entry) {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('visible');
                    }
                });
            }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });
            reveals.forEach(function(el) { observer.observe(el); });
        })();

        // ===== MOUSE-FOLLOW 3D TILT =====
        (function() {
            var cards = document.querySelectorAll('.tilt-card');
            cards.forEach(function(card) {
                card.addEventListener('mousemove', function(e) {
                    var rect = card.getBoundingClientRect();
                    var x = (e.clientX - rect.left) / rect.width - 0.5;
                    var y = (e.clientY - rect.top) / rect.height - 0.5;
                    card.style.transform = 'perspective(800px) rotateY(' + (x * 8) + 'deg) rotateX(' + (-y * 8) + 'deg) translateZ(10px)';
                });
                card.addEventListener('mouseleave', function() {
                    card.style.transform = 'perspective(800px) rotateY(0deg) rotateX(0deg) translateZ(0px)';
                });
            });
        })();

        // ===== PARALLAX ON SCROLL =====
        (function() {
            var sections = document.querySelectorAll('.parallax-section');
            if (!sections.length) return;
            window.addEventListener('scroll', function() {
                var scrollY = window.pageYOffset;
                sections.forEach(function(s) {
                    var speed = parseFloat(s.dataset.speed || 0.05);
                    var offset = (scrollY - s.offsetTop) * speed;
                    s.style.transform = 'translateY(' + offset + 'px)';
                });
            }, { passive: true });
        })();
    </script>
"""

AMBIENT_HTML = """
    <div class="ambient-glow" style="top:30%;left:20%;"></div>
    <div class="ambient-glow-2" style="top:60%;right:10%;"></div>
"""

import re

files_config = {
    'templates/login.html': {
        'cards': [('login-card', 'tilt-card')],
        'reveals': [
            ('class="login-title"', 'class="login-title reveal"'),
            ('class="login-subtitle"', 'class="login-subtitle reveal"'),
            ('class="form-group"', 'class="form-group reveal"'),
            ('class="secure-badge"', 'class="secure-badge reveal"'),
        ],
    },
    'templates/register.html': {
        'cards': [('register-card', 'tilt-card')],
        'reveals': [
            ('class="card-title"', 'class="card-title reveal"'),
            ('class="card-subtitle"', 'class="card-subtitle reveal"'),
            ('class="form-group"', 'class="form-group reveal"'),
        ],
    },
    'templates/dashboard.html': {
        'cards': [('stat-card', 'tilt-card')],
        'reveals': [
            ('class="page-title"', 'class="page-title reveal"'),
            ('class="audit-section"', 'class="audit-section reveal"'),
            ('class="map-container"', 'class="map-container reveal-scale"'),
        ],
    },
    'templates/analytics.html': {
        'cards': [('analytics-card', 'tilt-card')],
        'reveals': [
            ('class="page-title"', 'class="page-title reveal"'),
            ('class="page-subtitle"', 'class="page-subtitle reveal"'),
        ],
    },
}

for fname, conf in files_config.items():
    c = open(fname, 'r', encoding='utf-8').read()

    # Skip if already done
    if 'OCEANX-STYLE' in c:
        print(f'Skipped (already done): {fname}')
        continue

    # 1. Inject CSS before </style>
    c = c.replace('</style>', ANIMATION_CSS + '    </style>')

    # 2. Add tilt-card class to cards
    for old_cls, new_cls in conf['cards']:
        # Add tilt-card alongside existing class
        c = c.replace(f'class="{old_cls}"', f'class="{old_cls} {new_cls}"')

    # 3. Add reveal classes
    for old_attr, new_attr in conf['reveals']:
        c = c.replace(old_attr, new_attr, 3)  # max 3 replacements

    # 4. Add ambient glow divs before </body>
    c = c.replace('</body>', AMBIENT_HTML + '</body>')

    # 5. Add JS before </body>
    c = c.replace('</body>', ANIMATION_JS + '\n</body>')

    open(fname, 'w', encoding='utf-8').write(c)
    print(f'Updated: {fname}')

print('OceanX animations added!')
