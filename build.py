"""Build the COR Active homepage.

Layout, typography and motion follow the owner's Framer project
(Calories copy, published at goodness-zebra-710061.framer.app).
Product copy comes from reference-data.json, reviewed against the COR app.

Run:      python3 build.py
Preview:  python3 -m http.server 4317 --bind 127.0.0.1 --directory dist
"""
from pathlib import Path
import json
import hashlib
from html import escape

# ── Links: paste the real ones here before launch, then rebuild ─────────
APP_STORE_URL = ''          # e.g. https://apps.apple.com/app/id0000000000
PRIVACY_URL = ''            # public privacy policy page
TERMS_URL = ''              # public terms page
SUPPORT_EMAIL = 'support@coractive.co'
PRO_PRICE = ''              # e.g. '9.99'  (leave empty to show "In app")
# ────────────────────────────────────────────────────────────────────────

ROOT = Path(__file__).parent
data = json.loads((ROOT / 'reference-data.json').read_text())
BRAND = 'COR'
DOWNLOAD = APP_STORE_URL or '#download'
DOWNLOAD_LABEL = 'Download for iPhone' if APP_STORE_URL else 'Coming soon'
AVAILABILITY = 'Built for iPhone' if APP_STORE_URL else 'Coming soon for iPhone'
ARROW = '<span aria-hidden="true">›</span>'
APPSTORE = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect width="24" height="24" rx="6" fill="#1d8cf8"/><path d="M8.1 16.6h7.8M9.6 16.6l3.9-8.9M14.4 16.6l-1.6-3.6M10.3 7.7l.8 1.8" stroke="#fff" stroke-width="1.6" stroke-linecap="round" fill="none"/></svg>'
NAV = [('Nutrition', '#how-it-works'), ('Ingredients', '#meal-deconstruct'), ('Strength', '#training-intro')]

def versioned_asset(name):
    digest = hashlib.sha256((ROOT / 'dist' / name).read_bytes()).hexdigest()[:12]
    return f'/{name}?v={digest}'


def img(name, alt='', cls='', eager=False):
    src = versioned_asset(f'assets/{name}') if name.startswith('brand/cor-') else f'/assets/{name}'
    return (f'<img src="{escape(src, quote=True)}" alt="{escape(alt)}" class="{cls}" '
            f'loading="{"eager" if eager else "lazy"}" decoding="async">')


def icon(name, cls='deco'):
    return img(data['icons'][name], '', cls)


def button(label=DOWNLOAD_LABEL, href=DOWNLOAD, cls='solid-button'):
    return f'<a class="{cls} dot-button" href="{escape(href, quote=True)}"><span class="dot-label">{escape(label)}</span></a>'


def section_header(index):
    t = data['sections'][index]['texts']
    return (f'<header class="section-header reveal"><h2>{escape(t[0])}</h2>'
            f'<p>{escape(t[1].replace("COR", BRAND))}</p></header>')


# ── Phone (shared by hero + how-it-works) ───────────────────────────────
NUTRIENT_ROWS = [('◎', '5g', 'Protein', 'n-protein'), ('⟋', '25g', 'Carbs', 'n-carbs'),
                 ('◈', '12g', 'Sugar', 'n-sugar'), ('◐', '12g', 'Fats', 'n-fat')]
nutrient_rows = ''.join(
    f'<li class="{c}"><i>{g}</i><span><b>{v}</b>{n}</span></li>' for g, v, n, c in NUTRIENT_ROWS)


def phone(cls=''):
    captures = [('questions', 'Add hidden ingredients and portion details in COR'),
                ('nutrition', 'Review calories, macros and serving size in COR'),
                ('home', 'Daily calories and macro targets in COR')]
    screens = ''.join(f'<img class="how-capture{ " active" if i == 0 else ""}" src="/assets/product/{name}.webp" alt="{alt}; illustrative records" loading="lazy" decoding="async" aria-hidden="{str(i != 0).lower()}">' for i, (name, alt) in enumerate(captures))
    return f'''<div class="real-flow-phone {cls}"><div class="real-flow-screen">{screens}</div>{img('brand/iphone-18-pro-max-glacier-portrait.png', '', 'real-flow-bezel')}</div>'''


def iphone_hero():
    return f'''<div class="hero-phone hero-iphone" role="img" aria-label="COR nutrition screen in the blue iPhone bezel, with illustrative records">
  <div class="iphone-screen-bed" aria-hidden="true"><img class="hero-demo-poster" src="/assets/product/avocado-camera-start.png" alt="" fetchpriority="high"><video class="hero-demo-video" muted playsinline preload="auto" poster="/assets/product/avocado-camera-start.png"><source src="/assets/product/avocado-demo.mp4" type="video/mp4"></video><canvas class="hero-status-clean" width="400" height="120"></canvas><div class="hero-demo-status"><span>9:41</span><svg viewBox="0 0 65 16" aria-hidden="true"><g fill="currentColor"><rect x="0" y="10" width="3" height="5" rx="1"/><rect x="5" y="7" width="3" height="8" rx="1"/><rect x="10" y="4" width="3" height="11" rx="1"/><rect x="15" y="1" width="3" height="14" rx="1"/></g><path d="M24 5q8-7 16 0M27 9q5-5 10 0" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><circle cx="32" cy="13" r="1.6" fill="currentColor"/><rect x="45" y="3" width="17" height="11" rx="3" fill="none" stroke="currentColor"/><rect x="47" y="5" width="13" height="7" rx="1" fill="currentColor"/><rect x="63" y="6" width="2" height="5" rx="1" fill="currentColor"/></svg></div></div>
  {img('brand/iphone-18-pro-max-glacier-portrait.png', '', 'iphone-bezel', True)}
</div>'''


# ── Food suggestions ───────────────────────────────────────────────────
FOOD = [  # name, good pick?, hint shown on hover
    ('Salad', True, 'Include the dressing'), ('Meat', True, 'Check the portion'),
    ('Ramen', True, 'Review the ingredients'), ('Chocolate', True, 'Choose your serving'),
    ('Pizza', True, 'Log by the slice'), ('Sandwhich', True, 'Add sauces and extras'),
    ('Salmon', True, 'Include cooking oil'),
]
food_orbit = ''.join(
    f'<button class="food-orbit food-{i}" data-recommendation="{"yes" if ok else "no"}" '
    f'aria-pressed="false" aria-label="{escape(n if n != "Sandwhich" else "Sandwich")}: {escape(hint)}">'
    f'<span class="food-bob">{icon(n)}</span><span class="food-hint"><em>{"✓" if ok else "×"}</em>{escape(hint)}</span></button>'
    for i, (n, ok, hint) in enumerate(FOOD))

# ── Burger ─────────────────────────────────────────────────────────────
burger_layers = [('HvjQmDxRBTKIbqDxNzJ0cUAK4fU.png', 'Top bun', 'Butter'),
                 ('H8sG3UXknbtlYDaq7sAodIzbnI.png', 'Grilled onion and tomato', 'Sauce'),
                 ('7eX4TRQB9ImxpRvIjFUsm5MYYI.png', 'Patty and cheese', 'Cooked in oil'),
                 ('tMaKfYWjAnAWOIq0SI15iAwub4.png', 'Lettuce', 'Dressing'),
                 ('O4R9JTspTUUYe3YUs6qsV3HZ09k.png', 'Bottom bun', 'Large portion')]
(ROOT / 'burger-layers.json').write_text(json.dumps(burger_layers))
burger = ''.join(
    f'<div class="burger-layer layer-{i}">{img(asset, alt)}'
    f'<span class="ingredient-tag"><span class="tag-thumb" style="background-image:url(/assets/{asset})"></span>{label}<i></i></span></div>'
    for i, (asset, alt, label) in enumerate(burger_layers))

# ── Feature cards ──────────────────────────────────────────────────────
graphics = [
    '<div class="calorie-widget"><div><span>Calorie Intake</span><small>388 Kcal 🥑</small></div><p><b>1,612</b> <em>/ 2000</em></p></div><div class="week">'
    + ''.join(f'<span class="{"selected" if day == "Sat" else ""}"><small>{day}</small>{i + 11}</span>' for i, day in enumerate(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'])) + '</div>',
    '<div class="food-plan"><div><b>Monday<br><span>6 Items</span></b><small>1,526 Kcal</small></div><div class="mini-foods">'
    + ''.join(icon(n) for n in ['Salad', 'Meat', 'Sandwhich', 'Meat']) + '<span>+2</span></div></div><div class="food-plan plan-ghost"><b>Tuesday<br><span>5 Items</span></b><small>1,544 Kcal</small></div>',
    '<div class="search-widget"><b>Search food items</b><div class="search-box"><span class="typed">Green Salads</span><span>⌕</span></div><p class="searching">Searching <i></i></p><div class="search-results"><p>' + icon('Salad') + '<span>Lettuce Tomato Salad<br><small>100 Kcal</small></span><i>›</i></p></div></div>',
    '<div class="barcode-widget"><div class="barcode"></div><i></i><i></i><i></i><i></i><div class="barcode-light"></div></div>',
]
features = ''.join(
    f'<article class="feature-card reveal" style="--d:{i % 2 * 90}ms"><div class="feature-graphic graphic-{i}">{graphics[i]}</div>'
    f'<div class="feature-copy"><h3>{escape(f["title"])}</h3><p>{escape(f["description"])}</p></div></article>'
    for i, f in enumerate(data['features']))


# ── How it works ───────────────────────────────────────────────────────
steps = [('Add the <br>details', 'Include hidden ingredients and choose a portion before a photo estimate.'),
         ('Review before <br>you log', 'Check the serving, calories and macros. Make changes before saving.'),
         ('See your <br>day', 'Keep your remaining calories and macro targets in view.')]

how_titles = ''.join(f'<h3 class="how-title{" active" if i == 0 else ""}">{t}</h3>' for i, (t, _) in enumerate(steps))
how_descs = ''.join(f'<p class="how-desc{" active" if i == 0 else ""}">{escape(d)}</p>' for i, (_, d) in enumerate(steps))
how_dots = ''.join(f'<button class="how-dot{" active" if i == 0 else ""}" data-step="{i}" aria-label="Step {i + 1}: {escape(t.replace("<br>", " "))}"></button>' for i, (t, _) in enumerate(steps))

barbell_assembly = '''<svg class="assembly-barbell" viewBox="0 0 1000 570" role="img" aria-label="Chrome COR Active weight plates gather into an upright stack as you scroll"><defs>
<g id="silver-plate"><image href="/assets/brand/cor-chrome-weight-plate.png" x="-290" y="-233" width="580" height="466" preserveAspectRatio="xMidYMid meet"/></g></defs>
<ellipse class="plate-ground" cx="518" cy="531" rx="240" ry="13" fill="#a8b3bc" opacity=".07"/>
<g transform="translate(552 274)"><g class="floating-plate" style="--spread: -24px;--spread-x:105px"><use href="#silver-plate"/></g></g>
<g transform="translate(526 282)"><g class="floating-plate" style="--spread:-12px;--spread-x:52px"><use href="#silver-plate"/></g></g>
<g transform="translate(500 290)"><g class="floating-plate" style="--spread:0px;--spread-x:-36px"><use href="#silver-plate"/></g></g></svg>'''



# ── Product showcase: one current app capture at a time ────────────────
showcase_items = [
    ('food', 'Hidden ingredients', 'questions', 'Add the details a photo can miss.',
     'Add oil, butter, sauces or other extras a photo may miss before reviewing your meal estimate.'),
    ('ingredients', 'Understand the grade', 'ingredients', 'See the reasons behind the grade.',
     'Review ingredient flags, positive findings and the explanation behind a product’s COR grade.')
]

showcase_tabs = ''.join(
    f'<button type="button" class="showcase-tab{" active" if i == 0 else ""}" role="tab" id="showcase-tab-{key}" '
    f'aria-controls="showcase-panel" aria-selected="{"true" if i == 0 else "false"}" tabindex="{"0" if i == 0 else "-1"}" '
    f'data-showcase="{key}" data-screen="/assets/product/{image_name}.webp" data-title="{escape(label)}" data-background="">'
    f'<span class="showcase-tab-number">0{i + 1}</span><span class="showcase-tab-title">{escape(label)}</span><span class="showcase-tab-arrow" aria-hidden="true">↗</span>'
    f'<span class="showcase-tab-description">{escape(description)}</span></button>'
    for i, (key, label, image_name, _, description) in enumerate(showcase_items))
showcase_image = img('product/questions.webp', 'COR food details screen, shown with illustrative records', 'showcase-screen', True)

nav_links = ''.join(f'<a class="lens-link" href="{h}">{t}</a>' for t, h in NAV)
hero_copy = 'Track your meals, understand ingredients and follow your strength training—all in COR.'
meal = data['sections'][2]['texts']
ai = data['sections'][5]['texts']
plates = [('CgUIeltv0Dq9CmMfit3NI4VHzY.png', 'Empty plate'), ('0S91gIGvUFBixLMM13HRQUucNwc.png', 'Omelet on plate'),
          ('gm6Geusoczh1lGedoY46WeMIBZs.png', 'Omelet and cheese'), ('RMrVeVtxfeVSJDV0ASPBXMU9U.png', 'Omelet, cheese and grilled chicken')]
plate_html = ''.join(img(a, alt, f'plate-layer plate-{i}') for i, (a, alt) in enumerate(plates))
ingredients = ''.join(f'<span class="ingredient ingredient-{i}">{icon(n)}</span>' for i, n in enumerate(['Omelet', 'Cheese', 'Chicken']))
contact_link = f'<a href="mailto:{escape(SUPPORT_EMAIL, quote=True)}">{escape(SUPPORT_EMAIL)}</a>' if SUPPORT_EMAIL else ''
legal_links = '<a href="/privacy/">Privacy policy</a><a href="/terms/">Terms of use</a>'
final_cta = button('Join the waitlist', '#waitlist')

html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>COR Active – Track the work. See the payoff.</title>
<meta name="description" content="Meals, weight, sets, reps and body fat—plus calories, ingredients and a score that shows the math. Join the COR Active launch waitlist.">
<link rel="canonical" href="https://coractive.co/">
<meta property="og:url" content="https://coractive.co/">
<meta name="theme-color" content="#030505">
<meta property="og:type" content="website"><meta property="og:title" content="COR Active – Track the work. See the payoff."><meta property="og:description" content="Meals, weight, sets, reps and body fat—plus calories, ingredients and a score that shows the math. Join the COR Active launch waitlist."><meta property="og:image" content="https://coractive.co/assets/brand/cor-og-preview.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="COR nutrition and training app screen with the message Track the work. See the payoff.">
<link rel="icon" href="{versioned_asset('favicon-32.png')}" sizes="32x32" type="image/png"><link rel="icon" href="{versioned_asset('favicon-64.png')}" sizes="64x64" type="image/png"><link rel="apple-touch-icon" href="{versioned_asset('apple-touch-icon.png')}">
<link rel="preload" href="{versioned_asset('assets/brand/cor-metal-wordmark.webp')}" as="image">
<link rel="stylesheet" href="/fonts.css"><link rel="stylesheet" href="{versioned_asset('style.css')}">
<script>try{{if(sessionStorage.getItem('cor-preloaded'))document.documentElement.classList.add('skip-preloader')}}catch(e){{}}</script>
<script src="{versioned_asset('app.js')}" defer></script><script type="module" src="{versioned_asset('original-components.js')}"></script><script type="module" src="{versioned_asset('sticky-original.js')}"></script></head>
<body class="cor-home">
<div class="preloader" aria-hidden="true"><div class="preloader-mark"><img src="{versioned_asset('assets/brand/cor-metal-wordmark.webp')}" alt=""><span class="preloader-shine"></span></div></div>
<div class="custom-cursor" aria-hidden="true"><span class="cursor-ring"></span><span class="cursor-dot"></span></div>
<a class="skip-link" href="#main">Skip to content</a><div class="ambient" aria-hidden="true"></div>
<nav class="nav-bar" aria-label="Main navigation"><a class="brand" href="#top" aria-label="{BRAND} home">{img('brand/cor-nav-wordmark.svg', BRAND, 'nav-wordmark', True)}</a><div class="nav-links lens-bar">{nav_links}<span class="lens" aria-hidden="true"><i></i><i></i><i></i><i></i></span></div>{button('Join the waitlist', '#waitlist', 'solid-button nav-download')}<button class="menu-toggle" aria-label="Open navigation menu" aria-expanded="false" aria-controls="mobile-menu"><span></span><span></span></button><div id="mobile-menu" hidden>{''.join(f'<a href="{h}">{t}</a>' for t, h in NAV)}</div></nav>
<main id="main" tabindex="-1">
<section class="hero" id="top"><header class="hero-header"><span class="iphone-badge">{APPSTORE} Coming soon for iPhone</span><h1>Track the work.<br><mark>See the payoff.</mark></h1><p>{escape(hero_copy)}</p>{button('Join the waitlist', '#waitlist', 'solid-button hero-cta')}</header>
<div class="hero-scene"><div class="hero-sticky"><div class="hero-phone-group">{iphone_hero()}
<div class="float-food float-salad">{icon('Salad')}</div><div class="float-food float-ramen">{icon('Ramen')}</div><div class="float-food float-pizza">{icon('Pizza')}</div><div class="float-food float-chocolate">{icon('Chocolate')}</div>
<div class="nutrition-toast toast-carbs"><i>⟋</i><span><b>25g</b>Carbs</span></div><div class="nutrition-toast toast-protein"><i>◎</i><span><b>5g</b>Protein</span></div><div class="nutrition-toast toast-sugar"><i>◈</i><span><b>12g</b>Sugar</span></div><div class="nutrition-toast toast-fat"><i>◐</i><span><b>12g</b>Fats</span></div>
<h2 class="know-heading">Know what<br>you’re eating</h2></div></div></div></section>



<section class="how-section section" id="how-it-works"><div class="how-sticky"><div class="how-left">{how_titles}</div>{phone('how-phone')}<div class="how-right">{how_descs}<div class="how-dots">{how_dots}</div></div></div></section>
<section class="meal-section section" id="meal-deconstruct"><header class="section-header reveal"><h2>The oil you can’t see still counts.</h2><p>A meal is more than what appears in a photo. Go beyond calories to understand what goes into it.</p></header><div class="burger-stage">{burger}</div></section>
<section class="ingredient-detail section" id="features"><span id="screens" class="anchor-alias"></span><div class="ingredient-detail-phone reveal"><div class="real-flow-phone"><div class="real-flow-screen"><img class="ingredient-grade-capture" src="/assets/product/ingredients.webp" alt="COR ingredient grade and findings, illustrative product" loading="lazy"></div>{img('brand/iphone-18-pro-max-glacier-portrait.png', '', 'real-flow-bezel')}</div></div><div class="ingredient-detail-copy reveal"><span class="eyebrow">INGREDIENT INSIGHTS</span><h2>Understand the grade.</h2><p>See the ingredient flags, positive findings and explanation behind a product’s COR grade.</p><p class="ingredient-detail-note">The details behind the score, in one view.</p></div></section>
<section class="barbell-section" id="training-intro"><div class="barbell-pin"><header class="section-header"><p class="assembly-eyebrow">FUEL. TRAIN. BUILD.</p><h2>Built one set at a time.</h2><p>From the food that fuels you to the work you put in.</p></header><div class="barbell-stage">{barbell_assembly}</div><a class="assembly-next" href="#strength">See your training in COR <span aria-hidden="true">↓</span></a></div></section>
<section class="training-story section" id="strength"><header class="section-header training-heading"><h2>Your training, in focus.</h2><p>Session history. Training volume. Muscle groups.</p></header><div id="original-sticky"><p>Training volume, recent sessions, personal records and weight trends in COR.</p></div><div class="strength-screen-links" aria-label="Enlarge training app screens"><button type="button" class="strength-screen-button dot-button dot-button-dark" data-screen="/assets/product/workout-history.webp" data-title="Workout history"><span class="dot-label">Workout history</span></button><button type="button" class="strength-screen-button dot-button dot-button-dark" data-screen="/assets/product/strength.webp" data-title="Strength overview"><span class="dot-label">Strength overview</span></button><button type="button" class="strength-screen-button dot-button dot-button-dark" data-screen="/assets/product/muscle-balance.webp" data-title="Muscle groups"><span class="dot-label">Muscle groups</span></button></div></section>

{(ROOT / 'waitlist-form.html').read_text()}

<section class="everyday-section" id="everyday" aria-label="COR everyday essentials"><div class="everyday-scene"><svg class="everyday-object everyday-bottle" viewBox="30 90 250 880" role="img" aria-label="Silver bottle"><image href="/assets/product/everyday-essentials.webp" width="1536" height="1024"/></svg><svg class="everyday-object everyday-wallet" viewBox="280 90 370 260" role="img" aria-label="Blue wallet"><image href="/assets/product/everyday-essentials.webp" width="1536" height="1024"/></svg><svg class="everyday-object everyday-can" viewBox="320 350 280 640" role="img" aria-label="Bloom drink"><image href="/assets/product/everyday-essentials.webp" width="1536" height="1024"/></svg><svg class="everyday-object everyday-bar" viewBox="915 120 600 240" role="img" aria-label="David protein bar"><image href="/assets/product/everyday-essentials.webp" width="1536" height="1024"/></svg><svg class="everyday-key" viewBox="1060 370 300 610" role="img" aria-label="Key fob placed sideways below the wallet"><image href="/assets/product/everyday-essentials.webp" width="1536" height="1024"/></svg><img class="everyday-watch" src="/assets/product/everyday-apple-watch.png" alt="Apple Watch with a metallic Milanese band and inactive display" loading="lazy" decoding="async" width="520" height="800"><div class="everyday-phone"><img class="everyday-screen" src="/assets/product/home.webp" alt="COR daily calorie and macro targets, with illustrative records" loading="lazy" decoding="async"><img class="everyday-bezel" src="/assets/brand/iphone-18-pro-max-glacier-portrait.png" alt="" loading="lazy" decoding="async"></div></div></section>
</main>
<dialog id="screen-viewer" aria-labelledby="screen-viewer-title"><button class="screen-close" aria-label="Close app screenshot">×</button><h2 id="screen-viewer-title">COR app screen</h2><p>COR interface · illustrative records</p><img alt=""></dialog>
<footer class="footer" id="legal"><div class="footer-top" id="contact"><div class="footer-about"><p>The nutrition and training app that shows its work.</p></div><div><h3>Product</h3><a href="#top">Home</a><a href="#waitlist">Join the waitlist</a><a href="/support/">Support</a>{contact_link}</div><div><h3>Legal &amp; Privacy</h3>{legal_links}</div></div>
<div class="copyright">© 2026 COR Active. All rights reserved.</div>
<div class="footer-mark-wrap"><a class="footer-metal" href="#top" aria-label="Back to top"><video autoplay muted loop playsinline preload="auto" aria-hidden="true" poster="{versioned_asset('assets/brand/cor-liquid-metal-poster.jpg')}"><source src="{versioned_asset('assets/brand/cor-liquid-metal.mp4')}" type="video/mp4"></video></a></div></footer>
</body></html>'''
(ROOT / 'dist/index.html').write_text(html)

def legal_page(title, slug, description, body, updated='November 1, 2026', draft=True):
    draft_notice = '<p><span class="draft-banner">DRAFT — FOR REVIEW</span></p>' if draft else ''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | COR Active</title><meta name="description" content="{escape(description, quote=True)}">
<meta name="robots" content="noindex,follow"><link rel="canonical" href="https://coractive.co/{slug}/">
<meta name="theme-color" content="#000000"><link rel="icon" href="{versioned_asset('favicon-32.png')}" sizes="32x32" type="image/png">
<link rel="stylesheet" href="/fonts.css"><link rel="stylesheet" href="{versioned_asset('style.css')}"></head>
<body class="legal-page"><a class="skip-link" href="#legal-main">Skip to content</a><nav class="legal-nav" aria-label="Main navigation"><a class="legal-brand" href="/">{BRAND}</a><a href="/support/">Support</a><a href="/terms/">Terms</a><a href="/privacy/">Privacy</a></nav><main id="legal-main" class="legal-document" tabindex="-1">
<header>{draft_notice}<h1>{escape(title)}</h1><p class="last-updated">Last updated: {escape(updated)}</p></header>
<article>{body}<p class="legal-top-link"><a href="mailto:{escape(SUPPORT_EMAIL, quote=True)}">Questions? Contact {escape(SUPPORT_EMAIL)}</a></p><a class="legal-top-link" href="/">Return to {BRAND} Active</a></article>
</main><footer class="legal-footer"><span>© 2026 COR Active</span><a href="/support/">Contact</a><a href="/terms/">Terms</a><a href="/privacy/">Privacy</a></footer></body></html>'''

def support_page():
    email = escape(SUPPORT_EMAIL, quote=True)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Support | COR Active</title><meta name="description" content="Get help with COR Active, restore purchases, manage subscriptions, and control your account and privacy.">
<link rel="canonical" href="https://coractive.co/support/"><meta name="theme-color" content="#000000">
<link rel="icon" href="{versioned_asset('favicon-32.png')}" sizes="32x32" type="image/png">
<link rel="stylesheet" href="/fonts.css"><link rel="stylesheet" href="{versioned_asset('style.css')}"><link rel="stylesheet" href="{versioned_asset('support.css')}"></head>
<body><a class="skip-link" href="#support-main">Skip to content</a><main id="support-main" class="legal-document support-document" tabindex="-1">
<header><a href="/" class="legal-top-link">← Back to COR Active</a><h1>COR Active Support</h1>
<p>Get help with your account, subscription, privacy choices or a problem in the app.</p></header>
<article>
<section class="support-contact" aria-labelledby="support-contact-title"><h2 id="support-contact-title">Contact support</h2>
<p>For private help with your account, billing or an issue you can’t resolve in the app, email us.</p>
<a class="support-email" href="mailto:{email}">{email}</a>
<p>Tell us what you tried, what happened, your device and iOS version, and the COR version or build number if available. Please don’t include passwords, sign-in codes, payment-card details or unnecessary health information. Remove personal information from screenshots.</p></section>
<h2>Sign-in and account access</h2>
<p>Use the same sign-in method you used to create your account: Apple, Google or email. For an email account, use the password-reset option on the sign-in screen and enter the code from the latest reset email. Check your spam folder if it does not arrive. Never send a sign-in or reset code to support.</p>
<p>If you cannot access your account, email support and describe the problem. Do not create a second account to try to recover records from your original account.</p>
<h2>Restore a purchase</h2>
<p>In COR, go to <strong>Settings → Restore Purchases</strong>. Use the Apple Account that made the original purchase. If you’re still on the subscription screen, tap <strong>Restore</strong> there.</p>
<h2>Manage or cancel a subscription</h2>
<p>In COR, go to <strong>Settings → Membership → Manage Subscription</strong>, or <a href="https://apps.apple.com/account/subscriptions/">manage subscriptions with Apple</a>.</p>
<p>Apple handles billing, trial eligibility and renewal. Deleting COR or deleting your COR account does not cancel a subscription. For an App Store refund request, use <a href="https://reportaproblem.apple.com/">Apple’s refund service</a>.</p>
<h2>Privacy, AI and Apple Health</h2>
<p>In COR, open <strong>Settings → Permissions → Privacy &amp; AI</strong> to review the separate permissions for AI content analysis and health coaching. You can also change COR’s Apple Health access in Apple Health or iOS Settings. Changing a permission stops future access covered by that permission; it does not automatically erase information already saved.</p>
<p>Read our <a href="/privacy/">Privacy Policy</a>. For help accessing, correcting or deleting your information, email <a href="mailto:{email}">{email}</a>. We may need to verify that the request concerns your account.</p>
<h2>Delete your account</h2>
<p>In COR, go to <strong>Settings → Account Info → Delete Account</strong>. Deleting your COR account does not cancel Apple billing. If you have an active subscription, <a href="https://apps.apple.com/account/subscriptions/">cancel it with Apple</a> separately to stop future renewals.</p>
<p>Account deletion is permanent. Records previously written to Apple Health may remain there; review or remove those separately in Apple Health. If you cannot sign in to request deletion, contact support.</p>
<h2>Report a problem or share an idea</h2>
<p>For a feature idea, use <strong>Feedback</strong> in COR Settings. For a problem, email support with the steps that reproduce it. If you are testing through TestFlight, you can also open <strong>TestFlight → COR Active → Send Beta Feedback</strong>. Keep account and billing details in private support email.</p>
<h2>Health questions</h2>
<p>COR provides general wellness and fitness information, including estimates that may be incomplete or inaccurate. It does not provide medical diagnosis or treatment. Contact a qualified healthcare professional for medical concerns.</p>
</article></main></body></html>'''


support_target = ROOT / 'dist/support'
support_target.mkdir(parents=True, exist_ok=True)
(support_target / 'index.html').write_text(support_page())

privacy_body = '''
<h2>About this policy</h2>
<p>COR Active (“COR,” “we,” or “our”) provides the COR iPhone and Apple Watch apps and related support services. This policy explains what information those services handle, why it is used, and the choices available to you. Contact <a href="mailto:support@coractive.co">support@coractive.co</a> with a privacy question or request. The launch waitlist has a separate <a href="/waitlist/privacy/">Waitlist Privacy Notice</a>.</p>
<h2>Accounts and information you save</h2>
<p>You can sign in using Apple, Google or an email account. We use Supabase for authentication, account storage and synchronization. Account information can include your name, email address, account identifier, sign-in provider and authentication records. Brevo delivers verification and password-reset emails on our behalf.</p>
<p>Depending on the features you use, COR handles your profile and birthday, goals, preferences, consent choices, meals and nutrition records, workouts, activity, weight and body measurements, notes, selected photos and other content you choose to provide. We use this information to provide the requested features, personalize your plan and keep saved account records consistent across devices. Not every record or photo stored on your device is automatically uploaded.</p>
<h2>Apple Health</h2>
<p>You control COR’s access through Apple Health permissions and COR’s settings. Supported information includes activity, workouts, nutrition, hydration, sleep, heart rate, weight and body composition. COR uses the categories you permit to display records and trends and support your plan. It can write records you log to Apple Health for the categories you enable.</p>
<p>Granting Apple Health access does not by itself enable automatic cloud synchronization of all Apple Health readings or permission to send them to an AI provider. COR records and summaries that you save to your account can be processed through Supabase. We do not sell health information or use it for advertising.</p>
<p>Changing permissions stops future access covered by those permissions. It does not automatically erase information already saved. Records previously written to Apple Health may remain after COR account deletion and can be managed separately in Apple Health.</p>
<h2>Optional AI features</h2>
<p>COR uses Google Gemini for AI features. COR provides separate choices for health-data coaching and analysis of content you select. Creating an account or granting Apple Health access does not by itself grant either AI permission.</p>
<p>With health-data permission, requests can include relevant meals, nutrition targets, workouts, steps, hydration, sleep, heart-rate measurements, weight, body composition, goals, coaching questions and photos you choose for a supported feature. Medical conditions you add can be included in an ingredient recap. Weekly coaching may be prepared while COR is closed when that feature is enabled.</p>
<p>With content-analysis permission, a selected meal, label, product or menu photo, workout screenshot, or food description can be sent for the requested analysis. AI results are estimates and can be incomplete or wrong. Review them before saving or relying on them.</p>
<p>COR uses a billing-enabled Gemini API project. Under Google’s paid-service terms, prompts and responses are not used to improve its general products. Google separately retains prompts, context and responses for 55 days for safety and abuse monitoring, with authorized review and policy-enforcement use as described in its <a href="https://aistudio.google.com/docs/usage-policies">abuse-monitoring policy</a>. This is not zero-retention processing. COR’s optional request-content storage in Google AI Studio is disabled for the GenerateContent API used by the app. See the <a href="https://aistudio.google.com/docs/terms">Gemini API terms</a> for details.</p>
<p>Change these choices in <strong>Settings → Permissions → Privacy &amp; AI</strong>. Revoking permission stops future authorized requests; it does not recall information already processed.</p>
<h2>Food and product information</h2>
<p>Food and product searches can send a search term, barcode or product description to the catalog service used for that lookup. Depending on the request, sources include USDA FoodData Central, Open Food Facts, Open Beauty Facts, FatSecret, Go-UPC, UPCitemdb and NIH’s Dietary Supplement Label Database. These services do not all receive every request. Catalog information and estimates can be incomplete or inaccurate.</p>
<p>Product information you contribute to a shared catalog can remain after account deletion with the deleted account’s attribution removed. This is distinct from your private food diary and account records.</p>
<h2>Subscriptions</h2>
<p>Apple processes App Store purchases. RevenueCat helps validate purchases, recognize and restore COR Pro access, and review subscription activity. It processes purchase, product, renewal and entitlement information, your COR account identifier, and device and app information, including a vendor device identifier. COR does not receive your full payment-card details from Apple.</p>
<p>RevenueCat also keeps country-level customer information from store transactions or an IP-derived country for subscription reporting. RevenueCat states that it discards the raw IP address after determining that country.</p>
<p>Manage or cancel renewal through your Apple account. Deleting COR or your COR account does not cancel a subscription. COR’s current account-deletion process does not automatically remove separate customer and subscription records held by RevenueCat. Contact <a href="mailto:support@coractive.co">support@coractive.co</a> to ask about those records or request their deletion.</p>
<h2>Diagnostics and usage information</h2>
<p>COR uses Sentry for crash and error diagnostics. The iPhone app filters reports to retain technical details such as app version, operating-system version, device model, crash information and error location while removing account identity, arbitrary message text, request content and user-entered app content. It does not attach screenshots or session recordings to those reports.</p>
<p>Server and service logs are separate from that iPhone filtering. They can contain technical request information, network addresses, account identifiers and product or error details used to operate the service, prevent abuse and investigate failures. We do not describe all diagnostic information as anonymous.</p>
<p>Some food searches place search terms in request URLs retained in operational logs alongside account identifiers. Service logs can also contain approximate location, such as city, region or country, used for operation, security and diagnostics.</p>
<p>PostHog usage-event delivery and diagnostic screen recording are paused in the launch candidate. Saving a usage-sharing preference does not start that collection. Historical events may remain in the service; changing a preference does not automatically erase them.</p>
<h2>Website, waitlist and support</h2>
<p>Cloudflare hosts and protects the website and processes the connection information needed to deliver it. The separate waitlist uses Brevo and Cloudflare Turnstile; its notice describes signup information, email tracking and spam protection.</p>
<p>Support email sent to <a href="mailto:support@coractive.co">support@coractive.co</a> is received through Zoho Mail. We receive your email address, message and any attachments you choose to send. The app’s email link does not automatically attach your health records. Please avoid sending passwords, sign-in codes, payment-card details or unnecessary health information. We use correspondence to handle your request and related account or security follow-up.</p>
<p>The in-app Feedback page opens COR’s public feedback board hosted by UserJot. Posts and information you choose to include there can be visible to other people. UserJot processes the account, post, vote and technical information needed for that service. Use private support email for account or billing issues, and do not post personal health information on the public board.</p>
<p>The feedback board also collects page visits, interactions and technical performance/error information to operate and improve that service. This is separate from COR’s paused PostHog collection.</p>
<h2>Retention and account deletion</h2>
<p>We keep account records to provide COR and maintain your account. In <strong>Settings → Account Info → Delete Account</strong>, you can request removal of your account and associated active COR records. The server removes account-owned records and inventoried uploaded photos before deleting the sign-in account. If a required step fails, deletion may need to be retried. After server confirmation, COR clears the deleted account’s recognized local records on this device.</p>
<p>There is no single deletion timer that covers every system. Account deletion does not automatically erase Apple purchase records, Apple Health records, separate RevenueCat records, UserJot posts or feedback-board accounts, historical diagnostics or analytics, AI-provider records, or support correspondence. Shared catalog facts can remain without the deleted account’s attribution. A third-party service’s separate logs, residual copies or legally required records are subject to that service’s controls and applicable requirements.</p>
<p>We use the purpose of the record, whether it is still needed to provide the service or handle an outstanding request, and applicable security, dispute and legal requirements to assess retention. Contact <a href="mailto:support@coractive.co">support@coractive.co</a> to request access, correction or deletion, including help with records outside the in-app deletion process. We will explain a limitation or retention requirement that applies rather than promise immediate erasure from every system.</p>
<h2>Your choices</h2>
<ul><li>Review AI permissions in <strong>Settings → Permissions → Privacy &amp; AI</strong>.</li><li>Manage COR’s Apple Health permissions in Apple Health or iOS Settings.</li><li>Open <strong>Settings → Permissions → Privacy &amp; AI → How Your Data Is Used → Export My Data</strong> for a JSON export of account records. Photos and sign-in credentials are excluded. If a source is unavailable, the export may identify missing sections so you can retry.</li><li>Request account deletion in <strong>Settings → Account Info → Delete Account</strong>.</li><li>Contact support for access, correction, deletion or questions about information held by a service provider. We may need to verify that the request concerns your account.</li><li>Use the unsubscribe link in waitlist emails to stop marketing messages. Unsubscribing does not automatically erase the contact or unsubscribe record.</li></ul>
<h2>Audience</h2>
<p>COR is intended for adults aged 18 and older. It is not intended for children or teens under 18. If you believe someone under 18 has supplied personal information through COR, contact support so we can review and address it.</p>
<h2>Security, processing locations and changes</h2>
<p>We use access controls and encrypted connections to protect information. No service can guarantee absolute security. COR and its providers may process information in the United States and other places where their services operate. Privacy rights and processing requirements can vary by location.</p>
<p>We do not sell personal information or share health information for advertising. We may disclose information when required by law or reasonably necessary to protect the service and its users. If the service or this policy changes, we will update the date and provide additional notice where required.</p>
'''

terms_body = '''
<p><strong>Draft for review:</strong> This draft describes the intended COR service. Confirm the bracketed company and jurisdiction details and review the final terms before publication.</p>
<h2>About COR</h2><p>COR is a nutrition and fitness app from COR Active. It offers food logging, nutrition information, workout tracking, progress tools, Apple Health connections, and optional AI-assisted features. The app is coming soon.</p>
<h2>Accounts</h2><p>You may create an account using Sign in with Apple or Google. Keep your sign-in details secure and provide accurate information. You can delete your account through Settings in the app. Account deletion removes your COR account and associated data from active systems, subject to the retention details in the Privacy Policy.</p>
<h2>Health and fitness information</h2><p>COR is for general wellness and fitness information. Calorie, nutrition, body-fat, workout, and AI-generated values may be estimates and can be incomplete or inaccurate. They are not medical advice, diagnosis, or treatment, and should not replace advice from a qualified health professional. Use your judgment and stop any activity that feels unsafe.</p>
<h2>Apple Health and connected services</h2><p>Apple Health access is optional and controlled by permissions on your device. You are responsible for reviewing those permissions and any third-party service terms that apply to services you choose to connect.</p>
<h2>Optional AI features</h2><p>AI-assisted features are optional and may produce inaccurate or incomplete results. You are responsible for reviewing an estimate or response before relying on it or saving it. When you choose an AI feature, the information shown in that feature may be sent to a service provider to generate a result.</p>
<h2>Subscriptions and payments</h2><p>A COR Pro subscription is required to access the main app. Monthly and annual plans are available. Any price, trial, renewal period, and cancellation terms will be shown before you confirm a purchase. App Store subscriptions are managed through your Apple account. <strong>[Confirm subscription terms and any trial details before launch.]</strong></p>
<h2>Acceptable use</h2><p>Do not misuse COR, interfere with its operation, attempt unauthorized access, or use it unlawfully. Do not submit content you do not have the right to use or that violates another person’s rights.</p>
<h2>Service availability and changes</h2><p>We may update, suspend, or discontinue features to maintain or improve the service, comply with law, or address safety or security concerns. We will provide notice where required.</p>
<h2>Intellectual property</h2><p>COR Active owns or licenses COR, its software, branding, and content. These terms give you a personal, limited, non-transferable right to use the app for its intended purpose. You keep ownership of content you submit, and authorize us to process it only as needed to provide the features you choose.</p>
<h2>Disclaimers and liability</h2><p>To the extent permitted by law, COR is provided as available and without guarantees that every result will be accurate, uninterrupted, or suitable for your needs. Nothing in these terms removes rights that cannot legally be limited. <strong>[Have counsel complete jurisdiction-specific warranty and liability language.]</strong></p>
<h2>Governing law and contact</h2><p><strong>[Confirm the contracting legal entity and governing-law jurisdiction before publication.]</strong> For questions, contact <a href="mailto:support@coractive.co">support@coractive.co</a>.</p>
'''

for slug, title, description, body in [
    ('privacy', 'Privacy Policy', 'How COR Active handles account, health, AI, subscription and support information, and how to manage your privacy.', privacy_body),
    ('terms', 'Terms of Use', 'Draft terms for using the COR Active health and fitness app.', terms_body)
]:
    target = ROOT / 'dist' / slug
    target.mkdir(parents=True, exist_ok=True)
    (target / 'index.html').write_text(legal_page(title, slug, description, body, updated='December 2, 2026' if slug == 'privacy' else 'November 1, 2026', draft=slug != 'privacy'))

# Standalone waitlist notice; remains a draft until approved for publication.
waitlist_privacy_body = '<p><strong>Scope:</strong> This notice covers the COR launch waitlist, related marketing emails and support messages about the waitlist. It is not the privacy policy for the COR iPhone or Apple Watch apps.</p>\n<h2>What we collect and why</h2><p>When you join the COR waitlist, we collect your email address and record your subscription choice, signup source and date. We use Brevo to manage the list and send COR launch news and occasional product updates.</p>\n<h2>Email tracking</h2><p>Brevo records email delivery, opens, clicks and unsubscribe activity. Open and click tracking can associate your interaction with your email address and collect technical information such as your IP address. We use this information to understand email delivery and engagement.</p>\n<h2>Spam protection</h2><p>We use Cloudflare Turnstile to help protect the signup form from automated abuse. Turnstile processes technical information, including IP address and browser information, to distinguish legitimate visitors from automated traffic.</p>\n<h2>Support messages</h2><p>If you contact support@coractive.co, we receive your email address and the contents of your message. Support email is received through Zoho Mail so we can receive and respond to your request. Please do not send health information when asking about the waitlist.</p>\n<h2>Unsubscribing and retention</h2><p>You can unsubscribe at any time using the link in our emails. Unsubscribing stops future COR marketing emails; it does not automatically delete your Brevo contact record or email history. We retain the unsubscribe status to help prevent further marketing messages. To request deletion of your information, contact support@coractive.co.</p>\n<h2>Your choices</h2><p>You can contact support@coractive.co to ask about access, correction or deletion of your waitlist information. This waitlist does not require you to create an app account or provide health information.</p>'
waitlist_privacy_target = ROOT / 'dist/waitlist/privacy'
waitlist_privacy_target.mkdir(parents=True, exist_ok=True)
waitlist_privacy_html = legal_page('Waitlist Privacy Notice', 'waitlist/privacy', 'How COR handles launch waitlist information.', waitlist_privacy_body).replace('November 1, 2026', 'November 13, 2026').replace('<p><span class="draft-banner">DRAFT — FOR REVIEW</span></p>', '')
(waitlist_privacy_target / 'index.html').write_text(waitlist_privacy_html)

not_found = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | COR Active</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/style.css"></head><body><main class="not-found"><h1>Page not found.</h1><p>That address doesn’t lead to a COR page. Head back to the site and keep going.</p><a class="solid-button dot-button" href="/"><span class="dot-label">Back to COR Active</span></a></main></body></html>'''
(ROOT / 'dist' / '404.html').write_text(not_found)
(ROOT / 'dist' / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://coractive.co/sitemap.xml\n')
(ROOT / 'dist' / 'sitemap.xml').write_text('''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://coractive.co/</loc></url>
  <url><loc>https://coractive.co/support/</loc></url>
  <url><loc>https://coractive.co/privacy/</loc></url>
  <url><loc>https://coractive.co/terms/</loc></url>
</urlset>
''')
# Brevo redirects to these pages after submission and after email verification.
# The pages themselves never add or confirm a contact; Brevo owns that state.
def waitlist_status_page(title, heading, message, detail, confirmed=False):
    symbol = ('<path d="m8 17 6 6 12-13"/>' if confirmed else
              '<rect x="5" y="8" width="26" height="20" rx="3"/><path d="m6 10 12 9 12-9"/>')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | COR Active</title><meta name="robots" content="noindex,follow">
<meta name="theme-color" content="#000000"><link rel="icon" href="{versioned_asset('favicon-32.png')}" sizes="32x32" type="image/png">
<link rel="stylesheet" href="{versioned_asset('fonts.css')}"><link rel="stylesheet" href="{versioned_asset('style.css')}"></head>
<body class="waitlist-result"><a class="skip-link" href="#main">Skip to content</a>
<header class="waitlist-result-header"><a href="/" aria-label="COR Active home">{img('brand/cor-nav-wordmark.svg', 'COR Active')}</a></header>
<main id="main" class="waitlist-result-main" tabindex="-1">
<svg class="waitlist-result-icon" viewBox="0 0 36 36" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{symbol}</svg>
<p class="waitlist-result-eyebrow">COR Active · Launch waitlist</p><h1>{escape(heading)}</h1>
<p class="waitlist-result-message">{escape(message)}</p><p class="waitlist-result-detail">{detail}</p>
<a class="solid-button dot-button" href="/#features"><span class="dot-label">Explore COR</span></a>
<p class="waitlist-result-help">Need a hand? <a href="mailto:{escape(SUPPORT_EMAIL, quote=True)}">{escape(SUPPORT_EMAIL)}</a></p>
</main><footer class="waitlist-result-footer"><a href="/privacy/">Privacy policy</a><span>© 2026 COR Active</span></footer>
</body></html>'''

for slug, title, heading, message, detail, confirmed in [
    ('check-email', 'Confirm your email', 'One more step.',
     'Check your inbox for an email from COR Active. Follow the confirmation link to join the waitlist.',
     'No email yet? Check your spam folder. If you entered the wrong address, <a href="/#waitlist">try again</a>.', False),
    ('confirmed', 'Welcome to the waitlist', 'You’re on the list.',
     'Thanks for confirming your email. We’ll send you early access news and let you know when COR launches.',
     'You can unsubscribe at any time using the link in our emails.', True)
]:
    target = ROOT / 'dist' / 'waitlist' / slug
    target.mkdir(parents=True, exist_ok=True)
    (target / 'index.html').write_text(waitlist_status_page(title, heading, message, detail, confirmed))

print('Built COR Active homepage, support, draft legal pages, waitlist confirmation pages, and SEO files')
