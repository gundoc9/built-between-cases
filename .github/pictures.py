# Draws the link-preview card (og-card.png), the Home Screen icon (icon.png) and the phone picture used on the My work page (phone.webp),
# and stores the page's own drawings as ready-made pictures (drawings.py).
# Run by .github/workflows/pages.yml on every upload; the pages are served over a local web server so the stored fonts in fonts/ load.
import functools, http.server, json, pathlib, re, sys, threading
from playwright.sync_api import sync_playwright
from PIL import Image
import drawings

root = pathlib.Path(__file__).resolve().parent.parent
page = root / 'index.html'
data = json.loads(re.search(r'<script id="hub-data" type="application/json">(.*?)</script>', page.read_text(encoding='utf-8'), re.S).group(1))
tools = [t for t in data['tools'] if not t.get('mine')]  # the curator's own are listed separately and left out of the counts
# each area with the colour of its syringe label on the page ('stripe' is the red and white striped one)
AREAS = [('airway', 'Airway', '#A3D963'), ('regional', 'Regional & access', '#C2B8AB'), ('drugs', 'Drugs & TIVA', '#FFE600'),
         ('eeg', 'EEG & monitors', '#FF8200'), ('vent', 'Ventilation', '#FF5A4F'), ('heart', 'Heart, blood & echo', '#DEBFD9'),
         ('icu', 'Intensive care', '#85C7E3'), ('safety', 'Crisis & safety', 'stripe'), ('periop', 'Before & after surgery', '#EDC282'),
         ('learning', 'Learning & practice', '#FFFFFF')]
summary = {
    'tools': len(tools),
    'makers': len({t['maker'] for t in tools}),
    'countries': len({t['cc'] for t in tools if t.get('cc')}),
    'areas': [[label, n, colour] for key, label, colour in AREAS if (n := sum(1 for t in tools if t['areas'][0] == key))],
}
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{server.server_address[1]}/'
with sync_playwright() as p:
    browser = p.chromium.launch()
    try:
        drawings.store(browser, base, root)  # first, so the phone picture below shows the page as readers get it
    except Exception as e:
        print('drawings not stored, the page draws live:', e)
    card = browser.new_page(viewport={'width': 1200, 'height': 630})
    card.goto(base + '.github/og.html', wait_until='networkidle')
    print('card', card.evaluate('d => window.render(d)', summary))
    card.wait_for_timeout(300)
    card.screenshot(path=str(root / 'og-card.png'))
    # the chalk grain makes a heavy file; 256 colours looks the same and keeps the card light enough for every app's link preview
    Image.open(root / 'og-card.png').convert('RGB').quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(root / 'og-card.png', optimize=True)
    icon = browser.new_context(viewport={'width': 180, 'height': 180}, device_scale_factor=3).new_page()
    icon.goto(base + '.github/icon.html', wait_until='networkidle')
    print('icon', icon.evaluate('d => window.render(d)', summary))
    icon.wait_for_timeout(200)
    big = root / '.github' / 'icon-540.png'
    icon.screenshot(path=str(big))
    Image.open(big).convert('RGB').resize((180, 180), Image.LANCZOS).save(root / 'icon.png', optimize=True)
    phone = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, color_scheme='light').new_page()
    phone.goto(base + 'index.html', wait_until='networkidle')
    phone.evaluate('document.fonts.ready.then(() => 0)')
    phone.add_style_tag(content='.controls{display:none!important}')
    phone.wait_for_timeout(400)
    shot = root / '.github' / 'phone.png'
    phone.screenshot(path=str(shot), clip={'x': 0, 'y': 0, 'width': 390, 'height': 487.5})
    Image.open(shot).convert('RGB').resize((592, 740), Image.LANCZOS).save(root / 'phone.webp', 'WEBP', quality=86, method=6)
    browser.close()
server.shutdown()
print('done', summary['tools'], 'tools')
