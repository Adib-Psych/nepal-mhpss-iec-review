"""Final-decision page, round 2 (5 Dec 2026): rows listed in data/round2.json appear for decision
with the partner-meeting version as a choice; an earlier final reopens; a final saved after the
round opened closes the row; saving the meeting choice posts that exact text.

Usage: python3 tests/decide_round2_check.py [base_url]  (default: the live review site)
Database calls are intercepted: nothing is read from or written to the real database.
"""
import json
import re
import sys
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'https://adib-psych.github.io/nepal-mhpss-iec-review/'
fails, posted = [], []

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={'width': 1280, 'height': 900})
    R2 = pg.request.get(BASE + 'data/round2.json').json()
    ids = sorted(R2['rows'])
    first, second = ids[0], ids[1]
    rows = {i: {'s': 'sugg', 'n': 1, 'need': 1, 'prop': 'x', 'alts': [{'t': 'x', 'by': ['Org']}], 'okBy': []} for i in ids}
    rows[first] = {'s': 'done', 'n': 1, 'need': 1, 'final': True, 'finalBy': 'CMC-Nepal', 'finalAt': '2026-12-02T03:00:00Z'}
    rows[second] = {'s': 'done', 'n': 1, 'need': 1, 'final': True, 'finalBy': 'CMC-Nepal', 'finalAt': '2026-12-06T03:00:00Z'}
    def status(ch):
        return {'updated': '2026-12-05T00:00:00Z', 'rows': {k: v for k, v in rows.items() if k.lower().startswith('c' + ch[2])}}
    def handle(route):
        req = route.request
        if req.method == 'POST':
            posted.append(json.loads(req.post_data))
            return route.fulfill(status=200, content_type='application/json', body='{}')
        ch = re.search(r'/status/(ch\d)', req.url).group(1)
        route.fulfill(status=200, content_type='application/json', body=json.dumps({'fields': {'json': {'stringValue': json.dumps(status(ch))}}}))
    pg.route('**firestore.googleapis.com/**', handle)
    pg.goto(BASE + 'decide.html')
    pg.wait_for_timeout(2500)
    open_ids = pg.eval_on_selector_all('.row:not(.done)', 'e=>e.map(x=>x.dataset.row)')
    done_txt = ' '.join(pg.eval_on_selector_all('.row.done h3', 'e=>e.map(x=>x.textContent)'))
    if first not in open_ids: fails.append('earlier final did not reopen in round 2')
    if second not in done_txt: fails.append('final saved after round 2 opened did not close the row')
    if len([i for i in ids if i in open_ids]) != len(ids) - 1: fails.append('not every round 2 row is listed for decision')
    card = pg.query_selector('.row[data-row="%s"]' % first)
    if not card or not card.query_selector('input[value="prev"]'): fails.append('earlier final not offered as a choice')
    target = next(i for i in ids if i not in (first, second))
    card = pg.query_selector('.row[data-row="%s"]' % target)
    pg.fill('#w-name', 'Test'); pg.fill('#w-email', 'test@example.org')
    m = card.query_selector('input[value="meeting"]')
    if not m: fails.append('meeting version not offered')
    else:
        m.check(); card.query_selector('[data-save]').click(); pg.wait_for_timeout(800)
        f = {k: v['stringValue'] for k, v in posted[-1]['fields'].items()} if posted else {}
        if f.get('text') != R2['rows'][target]['meeting'] or f.get('kind') != 'final': fails.append('saved text is not the meeting version')
    b.close()

for f in fails:
    print('FAIL', f)
print('decide round 2 check: ' + ('OK' if not fails else '%d failure(s)' % len(fails)))

# 5 Dec 2026: live status unreadable (429) -> page falls back to the locked status, rows still listed
from playwright.sync_api import sync_playwright as _spw
with _spw() as _pw:
    _b = _pw.chromium.launch(); _pg = _b.new_page()
    _pg.route('**/firestore.googleapis.com/**', lambda r: r.fulfill(status=429, body='{}'))
    _pg.goto(BASE + 'decide.html'); _pg.wait_for_timeout(3000)
    _t = _pg.inner_text('body')
    _ok = 'as they stood on 5 December 2026' in _t and 'cannot be read right now' not in _t
    _b.close()
print('decide fallback check: ' + ('OK' if _ok else 'FAIL'))
if not _ok: sys.exit(1)

sys.exit(1 if fails else 0)
