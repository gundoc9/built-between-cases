# Writes a plain copy of the list into index.html, grouped by type (Simulators, Clinical references and calculators, ...),
# for search tools and AI assistants that read a page's text without running its JavaScript. In a browser the page's
# script swaps the copy for the usual index, so nobody sees it. Also fills the counts and the links-opened date the
# same way the script does. The publish step runs it each time the page goes live; to run it by hand:
# python .github/plain_list.py
import html, json, pathlib, re, unicodedata

root = pathlib.Path(__file__).resolve().parent.parent
page = root / 'index.html'
text = page.read_text(encoding='utf-8')
data = json.loads(re.search(r'<script id="hub-data" type="application/json">(.*?)</script>', text, re.S).group(1))
tools = data['tools']
AREA = dict(json.loads(re.search(r"const AREAS = (\[\[.*?\]\]);", text).group(1).replace("'", '"')))

# Each heading and the kinds of tool that go under it. A kind not listed here goes under Other tools, so no tool is ever dropped.
TYPES = [
    ('Simulators', ['Simulator']),
    ('Clinical references and calculators', ['Reference', 'Bedside reference', 'Cognitive aid', 'Decision support', 'Calculator', 'Toolkit', 'Patient guide']),
    ('Teaching sites, courses and question banks', ['Teaching site', 'Course', 'Question bank', 'AI coach']),
    ('Literature and trials', ['Literature feed', 'Literature digest', 'Trials index', 'Trials atlas']),
    ('Records and logbooks', ['ICU record', 'Logbook', 'Data capture']),
]
OTHER_HEADING = 'Other tools'
OWN_HEADING = 'My own, listed separately'
HOW = {'post': 'maker’s post', 'email': 'maker’s email', 'address': 'from its address', 'code': 'from its code', 'page': 'from its page', 'site': 'makers’ site', 'own': ''}
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
MONTH = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
e = lambda s: html.escape(s, quote=True)

others = [t for t in tools if not t.get('mine')]
own = [t for t in tools if t.get('mine')]
kind_to_type = {k: heading for heading, kinds in TYPES for k in kinds}
heading_of = lambda t: kind_to_type.get(t['kind'], OTHER_HEADING)


def sort_key(t):  # newest first, as the page's own list does
    w = t.get('when')
    key = '0000-00' if not w else w if len(w) == 7 else w + '-00'
    name = unicodedata.normalize('NFD', t['name']).encode('ascii', 'ignore').decode().casefold()
    return (-int(key.replace('-', '')), bool(t.get('mine')), name)


def when(t):  # the same words as the date line on each entry
    parts = []
    w = t.get('when')
    if w and len(w) == 7:
        parts.append(MONTH[int(w[5:]) - 1] + ' ' + w[:4])
    elif w:
        parts.append(w)
    if t.get('cap'):
        parts.append(t['cap'])
    return ' · '.join(parts) or 'no date'


def item(t):
    chips = ['Built with ' + t['built'] + (' · ' + HOW[t['how']] if HOW.get(t.get('how')) else '') if t.get('built') else 'AI use not stated']
    if t.get('free'):
        chips.append('Free')
    if t.get('lic'):
        chips.append(('Open licence ' if t['lic'].startswith('CC') else 'Open source ') + t['lic'])
    chips.append(t['plat'])
    lines = [f'<li><h3><a href="{e(t["url"])}">{e(t["name"])}</a></h3>',
             f'<p>{e(t["kind"])} · {e(AREA[t["areas"][0]])} · {e(when(t))}</p>',
             f'<p>{e(t["maker"])} · {e(t["role"])}</p>',
             f'<p>{e(t["sum"])}</p>',
             f'<p>{e(" · ".join(chips))}</p>']
    if t.get('note'):
        lines.append(f'<p class="note">{e(t["note"])}</p>')
    return ''.join(lines) + '</li>'


def group(heading, items):
    rows = '\n'.join(item(t) for t in sorted(items, key=sort_key))
    return f'<div class="grp"><h2>{e(heading)}</h2><span class="n">{len(items)}</span></div>\n<ul class="plain-list">\n{rows}\n</ul>'


blocks = [group(h, [t for t in others if heading_of(t) == h]) for h in [h for h, _ in TYPES] + [OTHER_HEADING]]
blocks = [b for b in blocks if '<li>' in b] + [group(OWN_HEADING, own)]
copy = '<!-- plain-list:start -->\n<div class="plain">\n' + '\n'.join(blocks) + '\n</div>\n<!-- plain-list:end -->'
assert sum(b.count('<li>') for b in blocks) == len(tools), 'every tool must appear once'

makers = len({t['maker'] for t in others})
countries = len({t['cc'] for t in others if t.get('cc')})
stats = ''.join(f'<span>{s}</span>' for s in [f'{len(others)} tools', f'{makers} makers', f'{countries} countries', f'{len(own)} of my own, listed separately'])
y, m, d = (int(x) for x in data['checked'].split('-'))

if '<!-- plain-list:start -->' in text:
    new = re.sub(r'<!-- plain-list:start -->.*?<!-- plain-list:end -->', lambda mo: copy, text, count=1, flags=re.S)
else:
    new = text.replace('<div id="list"></div>', '<div id="list">' + copy + '</div>', 1)
assert copy in new, 'could not find the list on the page'
new = re.sub(r'(<p class="stats" id="stats">).*?(</p>)', lambda mo: mo.group(1) + stats + mo.group(2), new, count=1, flags=re.S)
new = re.sub(r'(<p class="count" id="count" aria-live="polite">).*?(</p>)', lambda mo: mo.group(1) + f'{len(others)} tools' + mo.group(2), new, count=1, flags=re.S)
new = re.sub(r'(<span id="checkedLine">).*?(</span>)', lambda mo: mo.group(1) + f'Links last opened {d} {MON[m - 1]} {y}.' + mo.group(2), new, count=1, flags=re.S)

# The machine-readable list in the page head should name the same tools; say so if it has fallen behind.
ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', new, re.S).group(1))
listed = [(i['item']['name'], i['item']['url'], i['item']['author']['name']) for i in ld['mainEntity']['itemListElement']]
if listed != [(t['name'], t['url'], t['maker']) for t in tools] or ld['mainEntity']['numberOfItems'] != len(tools):
    print('Note: the structured list in the page head does not match the tools; update it too.')

page.write_text(new, encoding='utf-8')
print(f'Plain copy written: {len(others)} tools under {len(blocks) - 1} headings, plus {len(own)} of my own.')
