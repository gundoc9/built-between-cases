# Stores the page's pencil and crayon drawings as ready-made pictures, so a reader's phone does not have to draw them stroke by
# stroke each time the page opens or changes between light and dark (slow in Safari). pictures.py runs this on every upload.
# It opens the page, which draws live when it finds no pictures, copies each drawing at an iPhone's sharpness, and writes
#   fonts/drawn-labels.webp, drawn-light.webp and drawn-dark.webp   the crayon labels, and the lines in dark ink and in chalk
#   a block with the id "drawn" in index.html                       where each drawing is in those pictures
# They go in fonts/ because the publish step copies that folder whole. If anything here fails, the page keeps drawing live.
import hashlib, io, json, pathlib, re
from PIL import Image

SCALE, LEVELS, EDGE = 3, 12, 26  # pixels per unit; steps of shading; depth of the tray's rim
BLOCK = re.compile(r'<!-- drawn:start -->.*?<!-- drawn:end -->\n?', re.S)
SHEET = """() => {
  const defs = document.querySelector('body > svg').outerHTML, ink = {}, root = document.documentElement;
  for (const v of ['light', 'dark']) { root.dataset.theme = v; ink[v] = getComputedStyle(root).getPropertyValue('--ink').trim(); }
  delete root.dataset.theme; root.style.setProperty('--ink', '#000');
  const rows = [...document.querySelectorAll('[data-cell]')].map(g => {
    const cell = g.dataset.cell, y = +g.dataset.y, H = cell[0] === 'f' ? +cell.slice(2) : +cell.split(':')[2], m = cell[0] === 'f' ? 0 : 14, c = g.querySelector('g.c');
    return {cell, y, from: y - m, h: H + 2 * m, fill: c ? c.dataset.fill.split(' ') : [], svg: g.outerHTML}; });
  let Y = 0; const html = rows.map(r => { r.top = Y; Y += r.h; return `<svg viewBox="-8 ${r.from} 370 ${r.h}" style="position:absolute;left:0;top:${r.top}px;width:370px;height:${r.h}px;overflow:hidden">${r.svg}</svg>`; }).join('');
  document.body.innerHTML = defs + `<div style="position:absolute;left:0;top:0;width:370px;height:${Y}px">${html}</div>`;
  const st = document.createElement('style');
  st.textContent = 'html,body{background:none!important}body::before{display:none!important}.body,.lbase,.hit,text{display:none!important}.lines .c,.labels .k{display:none!important}';
  document.head.append(st);
  return {ink, height: Y, rows: rows.map(({svg, ...r}) => r)}; }"""


def rgb(h):
    h = h.lstrip('#'); h = ''.join(c * 2 for c in h) if len(h) == 3 else h
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def boxes(a, frame):  # the parts of a drawing that hold anything, trimmed; the tray's rim is cut into its four sides
    w, h = a.size; e = EDGE * SCALE
    parts = [(0, 0, w, e), (0, h - e, w, h), (0, e, e, h - e), (w - e, e, w, h - e)] if frame else [(0, 0, w, h)]
    for x0, y0, x1, y1 in parts:
        b = a.crop((x0, y0, x1, y1)).getbbox()
        if b: yield (max(x0 + b[0] - 1, x0), max(y0 + b[1] - 1, y0), min(x0 + b[2] + 1, x1), min(y0 + b[3] + 1, y1))


def pack(sizes):  # upright strips beside a column of the rest
    wide = max(w for w, h in sizes if w > 90); x = wide + 2; y = 0; at = []
    for w, h in sizes:
        if w <= 90: at.append((x, 0)); x += w + 2
        else: at.append((0, y)); y += h + 2
    return at, (max(x if x > wide + 2 else wide, wide), max([y] + [h for w, h in sizes]))


def store(browser, base, root):
    page = root / 'index.html'; text = page.read_text(encoding='utf-8')
    clean = BLOCK.sub('', text)
    if clean != text: page.write_text(clean, encoding='utf-8')
    tab = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=SCALE, color_scheme='light').new_page()
    tab.goto(base + 'index.html', wait_until='networkidle')
    sheet = tab.evaluate(SHEET); rows = sheet['rows']
    if not rows: raise RuntimeError('the page has no live drawings to copy')
    tab.set_viewport_size({'width': 390, 'height': sheet['height'] + 10}); shots = {}
    for layer in ('lines', 'labels'):
        tab.evaluate("l => { document.documentElement.className = 'js ' + l; }", layer); tab.wait_for_timeout(300)
        shots[layer] = Image.open(io.BytesIO(tab.screenshot(clip={'x': 0, 'y': 0, 'width': 370, 'height': sheet['height']}, omit_background=True))).convert('RGBA')
    tab.context.close()
    steps = [round(round(v / 255 * (LEVELS - 1)) / (LEVELS - 1) * 255) for v in range(256)]
    cells = {r['cell']: {'label': [], 'ink': []} for r in rows}; files = {}
    for layer, kind in (('lines', 'ink'), ('labels', 'label')):
        parts = []
        for r in rows:
            shot = shots[layer].crop((0, r['top'] * SCALE, 370 * SCALE, (r['top'] + r['h']) * SCALE)); a = shot.getchannel('A').point(steps)
            for b in boxes(a, r['cell'][0] == 'f'):
                colour = None
                if kind == 'label':  # flat colour, or the two of the striped label told apart by their green
                    fills = [rgb(f) for f in r['fill']]; colour = Image.new('RGB', (b[2] - b[0], b[3] - b[1]), fills[-1])
                    if len(fills) == 2: colour.paste(fills[0], mask=shot.getchannel('G').crop(b).point([255 if g < 172 else 0 for g in range(256)]))
                parts.append((r, b, a.crop(b), colour))
        at, size = pack([(b[2] - b[0], b[3] - b[1]) for _, b, _, _ in parts])
        for (r, b, _, _), (x, y) in zip(parts, at):
            cells[r['cell']][kind].append([x, y, b[2] - b[0], b[3] - b[1], round(b[0] / SCALE - 8, 3), round(b[1] / SCALE + r['from'] - r['y'], 3)])
        for name in (('light', 'dark') if kind == 'ink' else ('labels',)):
            out = Image.new('RGBA', size, (0, 0, 0, 0))
            for (_, _, a, colour), (x, y) in zip(parts, at):
                tile = (colour or Image.new('RGB', a.size, rgb(sheet['ink'][name]))).convert('RGBA'); tile.putalpha(a)
                out.paste(tile, (x, y), a.point([0] + [255] * 255))
            f = io.BytesIO(); out.save(f, 'WEBP', lossless=True, quality=100, method=6); f = f.getvalue(); path = f'fonts/drawn-{name}.webp'
            (root / path).write_bytes(f); files[name] = {'src': f'{path}?v={hashlib.sha256(f).hexdigest()[:10]}', 'w': size[0], 'h': size[1]}
            print(f'drawings: {path} {size[0]} x {size[1]}, {len(f) // 1024} KB')
    data = json.dumps({'scale': SCALE, **files, 'cells': cells}, separators=(',', ':'))
    ready = lambda name, scheme='': f'<link rel="preload" as="image" type="image/webp" href="{files[name]["src"]}"{scheme}>'
    link = '<link rel="stylesheet" href="fonts/fonts.css">\n'; hub = '<script id="hub-data" type="application/json">'
    if clean.count(link) != 1 or clean.count(hub) != 1: raise RuntimeError('the page has changed: no place for the pictures')
    head = '\n'.join([ready('labels'), ready('light', ' media="(prefers-color-scheme: light)"'), ready('dark', ' media="(prefers-color-scheme: dark)"')])
    new = clean.replace(link, link + '<!-- drawn:start -->' + head + '<!-- drawn:end -->\n').replace(hub, '<!-- drawn:start --><script id="drawn" type="application/json">' + data + '</script><!-- drawn:end -->\n' + hub)
    page.write_text(new, encoding='utf-8')
    print(f'drawings: {len(rows)} stored as pictures')
