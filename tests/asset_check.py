"""Asset check: the site carries only the files its pages use, and stays well under the GitHub Pages limit.

Locks the clean-up of 4 Dec 2026 (264 superseded files no longer used by any page were removed;
site tree from 728 MB to about 480 MB). GitHub Pages publishes sites of at most 1 GB.
Usage: python3 tests/asset_check.py   (run from the repository root)
Exit code 1 if a file under assets/ is used by no page, data file or the asset manifest,
if a page or data file points to a missing asset, or if the site tree passes 850 MB.
"""
import json, os, re, sys

LIMIT_MB = 850
SOURCES = ['index.html', 'decide.html', 'proof-status.js', 'characters.json',
           'data/series.json', 'data/cast.json', 'data/translation.json']

text = ''.join(open(f, encoding='utf-8').read() for f in SOURCES if os.path.exists(f))
manifest = {x['path'] for x in json.load(open('asset-manifest.json'))}
files = [os.path.join(d, x).replace('\\', '/') for d, _, fs in os.walk('assets') for x in fs]

unused = [p for p in files if p not in manifest and p not in text and os.path.basename(p) not in text]
pointed = set(re.findall(r'assets/[A-Za-z0-9_./-]+\.(?:jpg|jpeg|png|pdf|svg|webp)', text))
missing = sorted(p for p in pointed if not os.path.exists(p))

size = 0
for d, dirs, fs in os.walk('.'):
    dirs[:] = [x for x in dirs if x != '.git']
    size += sum(os.path.getsize(os.path.join(d, x)) for x in fs)
size_mb = size / 1e6

for p in sorted(unused):
    print('UNUSED', p)
for p in missing:
    print('MISSING', p)
print(f'site tree {size_mb:.0f} MB (limit {LIMIT_MB} MB); {len(files)} asset files')
if unused or missing or size_mb > LIMIT_MB:
    sys.exit(1)
