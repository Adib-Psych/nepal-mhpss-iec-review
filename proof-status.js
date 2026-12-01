/* Proofreading status per text row (After the Flood IEC review site).
   Rule (owner decision, 14 Nov 2026): a SAFETY or CHECK row is done when two reviewers
   say Correct; any other row when one reviewer says Correct. A proposed correction is done
   only when a second reviewer proposes the same Nepali (Agree). Disagreement = decide.
   The latest check of each reviewer (by email) counts.
   Final decision (owner decision, 1 Dec 2026): where reviewers disagree, the designated
   adjudicator (CMC-Nepal, Laxman Nath) chooses the final Nepali on the Final decision page.
   A 'final' entry from an adjudicator email closes the row (s = done, final = true).
   For rows still open, the status lists the versions on the table (by organisation, no names).
   Shared by index.html, decide.html and the sync. */
(function (g) {
  function computeStatus(entries, rows, adjudicators) {
    var need = {}, by = {}, out = {}, fin = {}, ne = {};
    var adj = (adjudicators || []).map(function (x) { return String(x).trim().toLowerCase(); });
    rows.forEach(function (r) { need[r.id] = (r.type === 'safety' || r.type === 'check') ? 2 : 1; ne[r.id] = r.ne; });
    var sorted = entries.slice().sort(function (a, b) { return (a.clientTime || '') < (b.clientTime || '') ? -1 : 1; });
    sorted.filter(function (e) { return e.kind === 'proof' && need[e.row]; })
      .forEach(function (e) { (by[e.row] = by[e.row] || {})[(e.email || '').trim().toLowerCase()] = e; });
    sorted.filter(function (e) { return e.kind === 'final' && need[e.row] && adj.indexOf((e.email || '').trim().toLowerCase()) >= 0; })
      .forEach(function (e) { fin[e.row] = e; });
    Object.keys(by).forEach(function (id) {
      var L = Object.keys(by[id]).map(function (k) { return by[id][k]; });
      var ok = L.filter(function (e) { return e.verdict === 'ok'; }).length, cnt = {}, ch = 0, orgs = {}, okBy = [];
      L.forEach(function (e) {
        var org = (e.org || '').trim();
        if (e.verdict === 'change') { var t = (e.text || '').trim(); if (t) { cnt[t] = (cnt[t] || 0) + 1; ch++; (orgs[t] = orgs[t] || []).indexOf(org) < 0 && orgs[t].push(org); } }
        else if (e.verdict === 'ok' && okBy.indexOf(org) < 0) okBy.push(org);
      });
      var texts = Object.keys(cnt).sort(function (a, b) { return cnt[b] - cnt[a]; }), top = texts[0], s;
      if (ch && texts.length === 1 && cnt[top] >= 2 && !ok) s = 'done';
      else if (ch && (ok || texts.length > 1)) s = 'decide';
      else if (ch) s = 'sugg';
      else s = ok >= need[id] ? 'done' : 'part';
      var o = { s: s, n: L.length, need: need[id] };
      if (top) o.prop = top;
      if (s === 'decide' || s === 'sugg') o.alts = texts.map(function (t) { return { t: t, by: orgs[t] }; }), o.okBy = okBy;
      out[id] = o;
    });
    Object.keys(fin).forEach(function (id) {
      var e = fin[id], o = out[id] || { n: 0, need: need[id] };
      o.s = 'done'; o.final = true; o.finalBy = (e.org || '').trim(); o.finalAt = e.clientTime || '';
      var t = (e.text || '').trim();
      if (e.verdict === 'keep' || !t || t === (ne[id] || '').trim()) delete o.prop; else o.prop = t;
      delete o.alts; delete o.okBy;
      out[id] = o;
    });
    return out;
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = computeStatus; else g.computeStatus = computeStatus;
})(this);
