"""Indicator check: the translation tab shows team progress as "Checked X of Y" and "Done Z".

Locks the fix of 5 Dec 2026. Before it, the page showed only "Team: X of Y done", so a
chapter whose rows had all been reviewed still read as half empty, and a failed status
read left the reviewer with no explanation.

Usage: python3 tests/indicator_check.py [base_url]   (default: the live review site)
Uses a synthetic status through window.PREVIEW_STATUS, so it reads nothing from the
database. Exit code 1 on any failure.
"""
import json
import re
import sys
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'https://adib-psych.github.io/nepal-mhpss-iec-review/'
GATE = "localStorage.setItem('iec-entry',JSON.stringify('2026-11-14'));"
fails = []

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.add_init_script(GATE + "window.PREVIEW_STATUS=async()=>null;")
    pg.goto(BASE + '#ch2/translation')
    pg.wait_for_timeout(1500)
    rows = pg.eval_on_selector_all('.tr-card tr[data-row]', 'e=>e.map(x=>x.dataset.row)')
    safe = pg.eval_on_selector_all('.tr-card tr.t-safety[data-row]', 'e=>e.map(x=>x.dataset.row)')
    if safe:   # 5 Dec 2026: an everyday row with one correction counts as done; use a SAFETY row here
        rows.remove(safe[0]); rows.insert(1, safe[0])
    if len(rows) < 3:
        fails.append('translation table did not load')
    # 1. status unavailable: an explanation, not an empty bar
    el = pg.query_selector('#chsum')
    if not el or 'unavailable' not in el.inner_text():
        fails.append('no message when status cannot be read')
    pg.close()

    # 2. synthetic status: row 1 done, row 2 waiting for a second reviewer, rest unchecked
    st = {'updated': '2026-12-05T00:00:00Z', 'rows': {rows[0]: {'s': 'done', 'n': 1, 'need': 1},
                                                    rows[1]: {'s': 'sugg', 'n': 1, 'need': 1, 'prop': 'x'}}}
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.add_init_script(GATE + 'window.PREVIEW_STATUS=async()=>(%s);' % json.dumps(st))
    pg.goto(BASE + '#ch2/translation')
    pg.wait_for_timeout(1500)
    el = pg.query_selector('#chsum')
    s = el.inner_text() if el else ''
    if not re.search(r'Checked\s+2\s+of\s+%d' % len(rows), s):
        fails.append('chapter summary: expected "Checked 2 of %d", got %r' % (len(rows), s))
    if not re.search(r'Done\s+1\b', s):
        fails.append('chapter summary: expected "Done 1", got %r' % s)
    if 'second reviewer: 1' not in s:
        fails.append('chapter summary: second-reviewer count missing')
    tn = pg.eval_on_selector_all('.tnum', 'e=>e.map(x=>x.textContent)')
    if not tn or not all(re.match(r'Checked \d+ of \d+ · Done \d+$', t) for t in tn):
        fails.append('section counts not in "Checked X of Y · Done Z" form: %r' % tn)
    if pg.evaluate('document.documentElement.scrollWidth') > 1440:
        fails.append('horizontal scroll at 1440 px')
    pg.close()

    # 3. phone width: no horizontal scroll
    pg = b.new_page(viewport={'width': 390, 'height': 900})
    pg.add_init_script(GATE + 'window.PREVIEW_STATUS=async()=>(%s);' % json.dumps(st))
    pg.goto(BASE + '#ch2/translation')
    pg.wait_for_timeout(1500)
    if pg.evaluate('document.documentElement.scrollWidth') > 390:
        fails.append('horizontal scroll at 390 px')
    b.close()

for f in fails:
    print('FAIL', f)
print('indicator check: ' + ('OK' if not fails else '%d failure(s)' % len(fails)))
sys.exit(1 if fails else 0)
