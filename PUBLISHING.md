# Publishing rules · After the Flood IEC review space

This site is the shared review space for partners and language reviewers. It shows two kinds of product, and nothing else:

1. **English products with Adib's design ACC.**
2. **Nepali drafts of those products with a layout ACC** (recorded by Claude on Adib's delegation after a layout check; not a language approval). Each is shown above its English product and labelled *Nepali · draft translation, language review pending · machine translation*, so native Nepali and MHPSS reviewers can read and comment on it.

Not uploaded: English drafts that wait for review or have a revision request, Nepali drafts without layout ACC, proofs and unselected alternatives. They stay in the working folders on Luna.

## Taking content down or putting it up (rule set 14 Nov 2026)

Why this rule exists: on 14 Nov 2026 at 05:00 NPT the 18 Nepali poster drafts were taken down because "not yet proofread" was read as "not approved". One question had also bundled them with two English leaflet drafts under a single option, "only ACC online". Native reviewers lost access until Adib asked for the drafts back at 11:00 NPT.

1. **Removing anything that is live needs Adib's own words naming that item or group.** A general principle such as "online only what has ACC" does not by itself remove a group that an earlier decision of his put up. Ask first.
2. **One question per group, never bundled.** English drafts, Nepali drafts, Health Talk Guides and the translation tab are separate questions. Each option says what changes for reviewers, for example "the Nepali reviewers will no longer see the 18 posters".
3. **"ACC" on this site has two levels.** Design ACC for English; layout ACC for Nepali drafts. A rule about "ACC only" keeps the layout-ACC Nepali drafts unless Adib says otherwise.
4. **"Not yet proofread" is never a reason to take a Nepali draft down from this site.** This site is where native proofreading happens; a draft allowed only after proofreading could never be proofread. Proofreading and clinical clearance are the gate for the later public website.
5. **Read before changing.** Before any change, read this file and the newest `mhpss-governance` / `iec` checkpoints. If a new instruction conflicts with a rule here, quote both to Adib and ask which one wins.
6. **Record every change.** Each publication or takedown gets a checkpoint event with Adib's words (quoted), the time, the list of items and the commit. When a rule changes, this file changes in the same commit.
7. **The later public website is a different place.** Community downloads there carry only products with design ACC plus language, clinical and distribution clearance.

## Chapter 1 owner approval and option mapping

On 12 November 2026, after viewing the comparison, Adib approved all three Chapter 1 posters and explicitly exchanged the B/C identities: **A = panorama r3 (unchanged); B = bench companionship r3.2 (previously C); C = structured composition r3 (previously B)**. All three catalogue entries now carry approval, not pending comparison status. Chapter-front locked copies on Luna use this current mapping; historical source directories and old web asset URLs retain their original identities for traceability. Use versioned current-label assets and the existing catalogue/viewer without changing page structure. This approval does not itself certify clinical, Nepali, rights or print clearance. The earlier pre-approval display exception for these two posters is superseded by this explicit approval; it never applied to other drafts.

## Who does what

| Who | Does |
|---|---|
| Adib | Approves a product (an explicit owner approval or lock) |
| Hermes | After approval: adds the approved poster or leaflet files and one entry in `data/series.json` |
| Claude | Health Talk Guides, translation rows in `data/translation.json`, page structure and QC |

## Before you publish a product

1. The approval is recorded in the `mhpss-governance` / `iec` checkpoint (owner approval or lock), and the chapter front on Luna has the `(locked)` copy.
2. The file you upload is byte-identical to that locked copy (compare SHA-256).
3. Nothing marked PROOF, unselected or pending is uploaded. The only drafts allowed are Nepali drafts with layout ACC (see the top of this file).
4. A Nepali draft goes into the `"ne"` object of its English entry: `version`, `pdf` (online), `print`, `image` or `online_image` and `print_image`, optional `note`. The file must be byte-identical to the layout-ACC file on Luna (print) or its light online copy.

## How to add an approved product

1. Put the files in `assets/series/ch{N}/`:
   - the exact PDF, named `poster-{Option}-{revision}.pdf`, `leaflet-{revision}.pdf` or `guide-{version}.pdf`;
   - a web preview JPEG, 1100 px wide for posters (1600 px for leaflet spreads, 1400 px for guides), quality about 82.
2. Add one entry to the right list (`poster`, `leaflet` or `guide`) of the chapter in `data/series.json`:

```json
{"label": "Option B", "version": "r4", "approved": "2026-11-11",
 "image": "assets/series/ch2/poster-B-r4.jpg", "pdf": "assets/series/ch2/poster-B-r4.pdf",
 "format": "A3 portrait · community wall poster"}
```

   A leaflet with two sides uses `"images": [outside, inside]` and `"captions": [..., ...]` instead of `"image"`. An optional `"note"` shows a short line under the product.
3. Do not edit `index.html` to add a product; the page reads `data/series.json`.
4. Do not replace an approved file in place. A newer approved revision is a new entry; remove the older entry only when Adib says it is superseded. When an entry is removed, remove its files from `assets/` in the same commit (the git history keeps them), so the site carries only what its pages use. GitHub Pages publishes sites of at most 1 GB; on 4 Dec 2026, 264 superseded files were removed and the site went from 728 MB to about 480 MB.
5. Run `python3 tests/asset_check.py` from the repository root; it must pass (no unused or missing assets, site under 850 MB).
6. Write a checkpoint event that names the files, their SHA-256 and the commit.

## Text on this site

- Partner-facing English only: no internal paths, agent names or working notes.
- `data/translation.json` holds the current Nepali text of the products on this site: posters from the poster message bank (13 Nov 2026) and leaflets from the leaflet message bank (14 Nov 2026), both with the round 1 native-review corrections of 22 Nov 2026 (poster text pack `poster-text-NE-R1-22Nov2026.json`, leaflet bank `leaflet-message-bank.EN-NE.R1-22Nov2026.json`), both in `02 Key Messages and Translation/Translation and Proofreading/` on Luna. Every row is a machine draft until a native Nepali and MHPSS reviewer has checked it; SAFETY rows are reviewed first. When a bank changes, the table and the Nepali files change together.
- Keep the disclosure: fictional illustrations, AI-assisted and developed under human direction; not a WHO website.

## Reviewer feedback

- Every product page has a feedback section: reviewers enter their name, organisation and email once, then send comments. Poster pages with more than one approved option also carry a poll (one preferred option per reviewer; the latest choice counts).
- Entries are stored in the review team's database (collection `feedback`). The page can only add entries; it cannot read, change or delete them, so votes and comments are never shown to other reviewers. The rules in force are kept in `backend/firestore.rules`.
- The poll and the comment box appear automatically from `data/series.json`; adding an approved product needs no extra step.
- Proofreading progress (5 Dec 2026): each section and the chapter summary show **Checked X of Y** (rows with at least one review) and **Done Z** (rows complete under the review rules), read from the `status` documents. When the status cannot be read, the page says so instead of showing an empty bar. "Checked by you" is kept in the reviewer's browser and is labelled "on this device". `tests/indicator_check.py` locks this; run it after any change to the translation tab.
- Final decision, round 2 (5 Dec 2026): `data/round2.json` lists rows where the corrections written at the partner meeting of 1 Dec 2026 differ from the online review (and four Chapter 1 help-box rows decided earlier). `decide.html` shows them with the meeting version as a choice; a final saved after `opened` closes the row, earlier finals reopen. Rows where the online reviewers differ still appear on their own. `tests/decide_round2_check.py` locks this.

The pages from the October 2026 consultation were removed on 14 Nov 2026; they remain in the repository history.

## Release names (15 November 2026)

- Two zones. The workspace on Luna (Assets and Versions, the Luna output page, Hermes) keeps production names with r and v numbers. Everything partners see uses release names only: the chapter folders, this site, the feedback records and the tracker on Thar Lay, emails to partners, and later the public website.
- Release name of a file: `Ch<chapter> <no.> <product> <EN|NE> - <release date>`, with no. 1–3 = Poster A/B/C, 4 = Leaflet, 5 = Health Talk Guide. The print file carries this name; the lighter copy adds `online` before the date.
- The release in use is set once in `data/series.json` (`release`) and in `data/translation.json` (`release`, and `files` per section). No r or v number is shown on the page.
- Every feedback entry records `release` and `file`; `version` keeps the production number for traceability. The asset register in the chapter folder (`00 Asset Register After the Flood`) links each release name to its production version and checksum.
- A new release: move the previous release files on Luna to `Assets and Versions/Releases/<release date>/`, place the new files at chapter level, rebuild the asset register, then update `release` and the asset paths here in one pull request.

## Layout check before every merge

Running text fills the width of its card; paragraphs carry no fixed `max-width` (fixed 15 Nov 2026: chapter header scene line, overview lead, characters intro, translation intro). Run `python3 tests/layout_width_check.py <preview url>` before merging and again on the live site.

## Owner-authorized Health Talk Guide review refresh · 20 November 2026

Adib explicitly requested the latest flip-chart Health Talk Guide as chapter-level online review editions, then authorized Hermes to publish while Claude was unavailable: “claude lg kehabisan token, km publikasikan skrg”. This scoped exception permits six English review drafts and their Nepali translation drafts, without granting design, language, clinical or distribution ACC. Each chapter has 14 screen-review pages: audience page, corresponding facilitator note, then shared references. Printing masters remain on Luna unchanged. Existing guide assets and historical feedback remain preserved; posters, leaflets, translation rows and their approvals are unchanged. Downloads remain disabled. This authorization supersedes the Claude-only guide publishing assignment for this refresh only.

## Owner-authorized Nepali refresh · 22 November 2026

Adib asked that the review page carry the latest Nepali versions, posters included: “Fokus kamu adalah memastikan bahwa halaman review untuk proofreading-nya sudah menggunakan versi terbaru, termasuk posternya di halaman GitHub.” (22 Nov 2026, 08:56 NPT). The Nepali drafts of all 18 posters (r2) and all six leaflets (Ch1, Ch2, Ch4 r3; Ch3, Ch5, Ch6 r2) now carry the round 1 native-review corrections; the translation table changed with them (36 rows, shown in green, each with a note saying whether the wording is the reviewer's own or carried over from the same Chapter 1 sentence, pending the reviewer's agreement). Earlier Nepali files stay in the repository; English products, Health Talk Guides and feedback are unchanged. Each Nepali draft keeps the label *language review pending*; the layout ACC of 22 Nov 2026 is a layout check only. The Nepali files carry their own date (`ne.release` = 22Nov2026, file names `ChN k … NE - 22Nov2026`), and proofreading entries record that date; the English release in use stays 15Nov2026 until the chapter folders move to the new release.

## Owner-authorized guide change · 22 November 2026

Adib, 22 Nov 2026, 12:51 NPT: “ganti guide di situs review ke format flip chart per topik”. The Health Talk Guide of every chapter now shows the flip chart in the 22 November format, English and Nepali: 16 pages per topic (topic front cover; each picture for the group followed by the facilitator notes on the back of the sheet; back board with “Read before you start” inside and the series back cover outside; every page labelled “Page n of 16 · Sheet s”). The pages are taken unchanged from the checked six-chapter flip chart book of 19 November; nothing was retyped. Files: `assets/series/chN/guide-flipchart-22Nov2026*` (online copies of the master files `ChN Flip Chart A5 EN/NE - <topic> - 22Nov2026.pdf` on Luna). The 20 November per-chapter review editions stay in the repository; earlier guide feedback is kept.


## Second check (5 to 8 December 2026)

- `data/second_check.json` lists every open row and the organisation(s) assigned to it: the 219 SAFETY and CHECK rows that need a second reviewer (the chapter owner, or CMC-Nepal for Chapter 3, never the organisation that made the first check) and the 184 rows not yet checked (Chapter 1: CMC-Nepal or NACP). Built from the status locked on 5 December 2026.
- The Translation tab matches the reviewer's typed organisation to a partner, shows "N rows to check · checked K", turns on "Show only the rows assigned to my organisation" by default, and keeps everyday rows visible when the SAFETY filter is on.
- Rows complete under the review rules are locked (no buttons). An everyday row with one proposed correction counts as done (validation standard of 5 December 2026); the database rule in proof-status.js and the sync is unchanged.
- Test: `tests/second_check_check.py`.
- Owner preview: add `?as=KOSHISH` (or CMC-Nepal, CWIN Nepal, NACP) before the # to see a partner's view read-only; nothing is sent.
- If the live status cannot be read (for example the daily database read quota), the Translation tab falls back to `data/status_baseline.json`, the status locked on 5 December 2026 (1,008 done, 219 waiting for a second reviewer, 81 differ, 184 open), and says so under the chapter summary.
- Hard lock (5 Dec 2026): only rows in `data/second_check.json` can be checked, and only by the organisation(s) named for the row; every other row shows why it is locked ("Completed · locked", "Assigned to …", "with the clinical reviewer", "Locked on 5 December 2026"). Product comments and poster choices are closed. Entry closes at `phase.closes` (8 Dec 2026, 23:59 Nepal time); to extend, change that date. Rows where reviewers differ appear on decide.html for the clinical reviewer.
- decide.html uses the same fallback to `data/status_baseline.json` when live status cannot be read, with a notice for the clinical reviewer.
