"""Second-check check: each reviewer sees the fixed list of rows assigned to their organisation.

Locks the fix of 5 Dec 2026 for the "I have finished but the site says not" problem: a
reviewer with the SAFETY-only filter on believed a chapter was complete. From 5 Dec the
Translation tab shows, per organisation, "N rows to check · checked K", filters to those
rows by default, keeps everyday rows visible even when the SAFETY filter is on, locks
completed rows, and counts an everyday row with one proposed correction as done
(validation standard of 5 Dec 2026).

Usage: python3 tests/second_check_check.py [base_url]   (default: the live review site)
Synthetic status through window.PREVIEW_STATUS; reads nothing from the database.
"""
import json, re, sys, urllib.request
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'https://adib-psych.github.io/nepal-mhpss-iec-review/'
GATE = "localStorage.setItem('iec-entry',JSON.stringify('2026-11-14'));"
def who(org): return "localStorage.setItem('iec-reviewer',JSON.stringify(%s));" % json.dumps({'name':'Test','org':org,'email':'t@example.org','credit':'org'})
SC = json.load(urllib.request.urlopen(BASE + 'data/second_check.json'))
TR = json.load(urllib.request.urlopen(BASE + 'data/translation.json'))
ch2 = [r for s in TR['chapters']['ch2'] for r in s['rows']]
mine = [r['id'] for r in ch2 if r['id'] in SC['rows'] and 'KOSHISH' in SC['rows'][r['id']]['org']]
gen_not_mine = next(r['id'] for r in ch2 if r['type'] == 'general' and r['id'] not in SC['rows'])
fails = []
st = {'updated': '2026-12-05T00:00:00Z', 'rows': {gen_not_mine: {'s': 'sugg', 'n': 1, 'need': 1, 'prop': 'x'},
                                                  mine[0]: {'s': 'done', 'n': 2, 'need': 2}}}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    # 1. KOSHISH reviewer (free-text organisation name), SAFETY filter on
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.add_init_script(GATE + who('Koshish Nepal') + 'window.PREVIEW_STATUS=async()=>(%s);' % json.dumps(st))
    pg.goto(BASE + '#ch2/translation'); pg.wait_for_timeout(1800)
    if not pg.is_checked('#onlymine'): fails.append('assigned-rows filter is not on by default')
    pg.check('#onlysafe'); pg.wait_for_timeout(300)
    vis = pg.eval_on_selector_all('.tr-card tr[data-row]', 'e=>e.filter(x=>x.offsetParent).map(x=>x.dataset.row)')
    want = set(mine[1:])
    if set(vis) != want: fails.append('visible rows %d, expected the %d open assigned rows' % (len(vis), len(want)))
    s = pg.inner_text('#minesum')
    if not re.search(r'KOSHISH: %d rows to check' % len(mine), s): fails.append('summary: %r' % s)
    if 'Checked 1' not in s: fails.append('summary should count the completed row: %r' % s)
    pg.uncheck('#hidedone'); pg.wait_for_timeout(300)
    lock = pg.inner_text('tr[data-row="%s"] .mine' % mine[0])
    if 'locked' not in lock: fails.append('completed row is not locked: %r' % lock)
    pg.uncheck('#onlymine'); pg.uncheck('#onlysafe'); pg.wait_for_timeout(300)
    gs = pg.get_attribute('tr[data-row="%s"]' % gen_not_mine, 'data-st')
    if gs != 'done': fails.append('everyday row with one correction should count as done, got %s' % gs)
    pg.close()
    # 2. no details entered
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.add_init_script(GATE + 'window.PREVIEW_STATUS=async()=>(%s);' % json.dumps(st))
    pg.goto(BASE + '#ch2/translation'); pg.wait_for_timeout(1500)
    if 'Enter your details' not in pg.inner_text('#minesum'): fails.append('no prompt without reviewer details')
    pg.close()
    # 3. NACP in Chapter 2: nothing assigned, no filter forced, pointer to other chapters
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.add_init_script(GATE + who('NACP') + 'window.PREVIEW_STATUS=async()=>(%s);' % json.dumps(st))
    pg.goto(BASE + '#ch2/translation'); pg.wait_for_timeout(1500)
    s = pg.inner_text('#minesum')
    if 'no rows to check in this chapter' not in s or 'Chapter 1' not in s: fails.append('NACP chapter 2: %r' % s)
    if pg.is_checked('#onlymine'): fails.append('filter forced on with no assigned rows')
    if pg.evaluate('document.documentElement.scrollWidth>innerWidth+1'): fails.append('phone: horizontal scroll')
    pg.close(); b.close()

# 4. read-only preview link (?as=ORG): same view, nothing sent
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 390, 'height': 844})
    sent = []
    pg.on('request', lambda r: sent.append(r.url) if r.method == 'POST' else None)
    pg.add_init_script(GATE + 'window.PREVIEW_STATUS=async()=>(%s);' % json.dumps(st))
    pg.goto(BASE + '?as=KOSHISH#ch2/translation'); pg.wait_for_timeout(1800)
    s = pg.inner_text('#minesum')
    if not re.search(r'KOSHISH: %d rows to check' % len(mine), s): fails.append('preview summary: %r' % s)
    btn = pg.query_selector('.tr-card tr.mrow:not([data-st=done]) button[data-pr=ok]')
    if btn: btn.click(); pg.wait_for_timeout(500)
    if sent: fails.append('preview sent a request: %s' % sent[:1])
    if 'Preview as KOSHISH' not in pg.inner_text('#whoslot'): fails.append('preview banner missing')
    b.close()

# 5. live status unreadable: the page falls back to the status locked on 5 Dec (not "everything open")
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.route('**/firestore.googleapis.com/**', lambda r: r.fulfill(status=429, body='{}'))
    pg.add_init_script(GATE + who('KOSHISH'))
    pg.goto(BASE + '#ch5/translation'); pg.wait_for_timeout(2500)
    s = pg.inner_text('#chsum')
    if not re.search(r'Done\s+205', s): fails.append('fallback: expected Done 205 in chapter 5, got %r' % s)
    if 'locked on 5 December' not in pg.inner_text('#stamp'): fails.append('fallback: no notice of the locked status')
    m = pg.inner_text('#minesum')
    if not re.search(r'KOSHISH: 41 rows to check', m): fails.append('fallback summary: %r' % m)
    b.close()

# 6. hard lock: only assigned rows can be checked; product feedback closed
not_assigned = next(r['id'] for r in ch2 if r['id'] not in SC['rows'] and r['id'] != gen_not_mine)
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.add_init_script(GATE + who('KOSHISH') + 'window.PREVIEW_STATUS=async()=>(%s);' % json.dumps(st))
    pg.goto(BASE + '#ch2/translation'); pg.wait_for_timeout(1800)
    pg.uncheck('#onlymine'); pg.uncheck('#hidedone'); pg.wait_for_timeout(300)
    t = pg.text_content('tr[data-row="%s"] .mine' % not_assigned)
    if 'Locked' not in t or pg.query_selector('tr[data-row="%s"] .mine button' % not_assigned): fails.append('row outside the list is not locked: %r' % t)
    if not pg.query_selector('tr[data-row="%s"] .mine button[data-pr=ok]' % mine[1]): fails.append('assigned open row has no buttons')
    pg.goto(BASE + '#ch2/poster'); pg.wait_for_timeout(1500)
    if pg.query_selector('#c-text') or 'closed on 5 December' not in (pg.inner_text('#fb') if pg.query_selector('#fb') else ''): fails.append('product feedback still open')
    pg.close()
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.add_init_script(GATE + who('NACP') + 'window.PREVIEW_STATUS=async()=>(%s);' % json.dumps(st))
    pg.goto(BASE + '#ch2/translation'); pg.wait_for_timeout(1800)
    pg.uncheck('#hidedone'); pg.wait_for_timeout(300)
    t = pg.text_content('tr[data-row="%s"] .mine' % mine[1])
    if 'Assigned to KOSHISH' not in t: fails.append('other organisation can still check a KOSHISH row: %r' % t)
    b.close()
print('second_check_check: ' + ('OK' if not fails else 'FAIL\n  ' + '\n  '.join(fails)))
sys.exit(1 if fails else 0)
