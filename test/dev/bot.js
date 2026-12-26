// A robot player for the real game: walks, looks, talks, shoots, buys and flies.
// window.runBot(seconds, skill, step) returns a summary of the run.
window.runBot = async (limit = 5400, skill = 1, step = 1 / 20) => {
  const mine = window.botId = (window.botId || 0) + 1;
  const B = BTR, { F, K, G, E, S } = B;
  const $$ = q => [...document.querySelectorAll('#ui ' + q)];
  const L = { hunts: 0, wrong0: 0, falls: 0, flights: 0, stuck: 0, jam: 0, by: {} };
  B.hold = 1;
  const ch = new MessageChannel(); let res; ch.port1.onmessage = () => res();
  const pause = () => new Promise(r => { res = r; ch.port2.postMessage(0); });
  let T = 0, field = null, fk = '', ft = 0, asked = new Set(), still = 0, key = '', since = 0, fell = 0, idle = 0, boardAt = '';
  const v = new G.THREE_V();
  const stop = () => { for (const k of ['up', 'down', 'left', 'right', 'run', 'aim', 'fire', 'lens']) K[k] = 0; };
  let goal = [0, 0];
  const go = (x, z, k, run = 1) => {
    goal = [x, z];
    const m = G.me();
    if (fk !== k || T - ft > 4) { field = G.flood(x, z); fk = k; ft = T; }
    const d = Math.hypot(x - m.pos.x, z - m.pos.z);
    if (d > 1.2 && G.down(field, m.pos.x, m.pos.z, v)) G.look(G.ang(v.x, v.z), -.05);
    else G.look(G.ang(x - m.pos.x, z - m.pos.z), -.05);
    K.up = 1; K.run = run; return d;
  };
  // face it, look again, then press E
  const use = (x, z) => { const m = G.me(); stop(); G.look(G.ang(x - m.pos.x, z - m.pos.z), -.05); B.tick(step, false); T += step; if (B.act) B.act.go(); };
  const btn = (re, sel = 'button') => $$(sel).find(b => !b.disabled && re.test(b.textContent));
  const fit = (p, j) => p.tr && Object.keys(j.t.known).every(k => p.tr[k] === j.t[k]);
  const spend = (s, n) => { T += n; s.time += n; };

  // remember the last things pressed, so a loop explains itself
  const trail = L.trail = [];
  document.addEventListener('click', e => { const b = e.target.closest?.('button'); if (b && window.botId === mine) { trail.push(Math.round(T) + ' ' + (document.querySelector('#talk .bx')?.textContent.slice(0, 50) || B.ui) + ' > ' + b.textContent.slice(0, 30)); if (trail.length > 14) trail.shift(); } }, true);
  while (T < limit) {
    for (let n = 0; n < 60; n++) {
      if (B.busy) break;
      if (F.dead) { if (!fell) { fell = 1; L.falls++; (L.fellAt ??= []).push(B.s.at + ' ' + (F.duel ? 'dax' : B.s.jobs.filter(j => j.to === B.s.at && j.st === 'go').map(j => j.type + j.tier))); } since = T; break; }
      const s = B.s;
      if (B.ui === 'end') {
        L.end = document.querySelector('.pan h2').textContent; L.mins = +(s.time / 60).toFixed(1);
        L.s = { day: s.day, cr: s.cr, done: s.done, let: s.let, wrong: s.wrong, tales: s.tales.length, dax: +s.dax.p.toFixed(1), lit: s.lit, mates: s.mates.length, up: Object.values(s.up).reduce((a, b) => a + b, 0) };
        stop(); return L;
      }
      const now = s.at + s.day + s.jobs.map(j => j.id + j.st + Object.keys(j.t?.known || {}).length + (j.found || 0)) + s.cr;
      if (now !== key) { key = now; since = T; }
      else if (T - since > 240) {
        L.stuck++; (L.stuckAt ??= []).push([trail.slice(-7).join(' ~ '), s.at, B.ui, s.jobs.map(j => j.type + j.st).join(), B.act?.label || '', 'goal ' + fk, goal.map(n => +n.toFixed(1)).join(), 'me ' + [G.me()?.pos.x ?? 0, G.me()?.pos.z ?? 0].map(n => +n.toFixed(1)).join(), s.stage + ' duel ' + (F.duel ? F.duel.mood : 'none') + ' id ' + mine + '/' + window.botId, 'warden ' + F.warden.toFixed(2), 'foes ' + F.list.filter(p => !p.down && (p.mood === 'hostile' || p.mood === 'flee')).map(p => p.role + ':' + p.mood + ':' + p.pos.distanceTo(G.me().pos).toFixed(0)).join(' ')].join('|'));
        since = T; const l = E.W.pts.land?.[0];
        if (l && G.me()) G.me().pos.set(l.x, E.floorAt(l.x, -l.y), -l.y);
        if (B.ui) B.close();
        if (L.stuck > 12) { L.end = 'stuck'; return L; }
      }
      if (B.ui === 'talk') {
        const text = document.querySelector('#talk .bx').textContent;
        const js = s.jobs.filter(j => j.t && j.to === s.at && j.st === 'go');
        const you = $$('.op button').filter(x => /You're/.test(x.textContent)); let b = null;
        if (you.length) {
          const p = F.list.find(q => q.talk);
          const i = js.findIndex(j => fit(p, j) && (Object.keys(j.t.known).length >= 3 || !F.pts.some(q => q.k === 'clue' && q.job === j)));
          if (i >= 0 && !asked.has(p)) { b = you[i]; asked.add(p); if (p.job === js[i]) L.hunts++; else L.wrong0++; }
          else { b = p.askedB ? btn(/pass/) : btn(/Seen anyone/); p.askedB = 1; }
        }
        if (!b && /You know what I did/.test(text)) b = btn(/Let them go/);
        b ??= btn(/Bring them|Come aboard|Finish it|Pay the fine|keeper\.|Relight|Land on/);
        const all = $$('.op button').filter(x => !x.disabled);
        b ??= all[Math.floor(Math.random() * Math.min(2, all.length))];
        b?.click(); spend(s, 3); continue;
      }
      if (B.ui === 'board') {
        const p = btn(/./, '.pay'); if (p) { p.click(); continue; }
        const c = $$('.take').filter(b => !b.disabled).map(b => ({ b, j: s.board[s.at].find(x => x.id == b.dataset.k) })).filter(x => x.j)
          .sort((a, b) => (b.j.to === s.at) * 2 - (a.j.to === s.at) * 2 + b.j.pay / a.j.pay - 1);
        if (c.length && S.jobSlots(s) > s.jobs.length) { const t = c[0].j.type; L.by[t] = (L.by[t] || 0) + 1; c[0].b.click(); }
        else { boardAt = s.day + s.at; B.close(); }
        spend(s, 7); continue;
      }
      if (B.ui === 'shop') { const b = btn(/./, '.buy'); if (b && s.cr > 90) b.click(); else B.close(); spend(s, 6); continue; }
      if (B.ui === 'map') {
        const sh = btn(/Work a shift/); if (sh) { sh.click(); L.shift = (L.shift || 0) + 1; continue; }
        const fix = btn(/Repair/); if (fix && s.hull < 60) { fix.click(); continue; }
        const others = Object.keys(S.WORLDS).filter(k => k !== s.at);
        let to = s.stage !== 'play' && s.at !== 'caldrith' ? 'caldrith' : s.jobs.find(j => j.st === 'go' && j.to !== s.at)?.to;
        to ??= others.filter(k => S.fare(s, k) <= s.cr).sort((a, b) => S.fare(s, a) - S.fare(s, b) + (s.seen[a] ? 6 : 0) - (s.seen[b] ? 6 : 0))[0];
        if (!to || S.fare(s, to) > s.cr) {
          L.poor = (L.poor || 0) + 1;
          const near = others.sort((a, b) => S.fare(s, a) - S.fare(s, b))[0];
          if (S.fare(s, near) <= s.cr) to = near; else { B.close(); boardAt = ''; spend(s, 5); continue; }
        }
        $$('.pl').find(b => b.dataset.k === to).click();
        const f = btn(/Fly to/); if (f) { L.flights++; f.click(); spend(s, 16); }
        break;
      }
      if (B.ui) { B.close(); continue; }
      if (!F.on) {
        B.tick(step, false); T += step;
        if (++idle > 60) { idle = 0; break; }
        continue;
      }
      idle = 0; fell = 0; stop();
      const m = G.me(); const hs = G.state(); L.low = Math.min(L.low ?? 1, hs.hp / hs.maxhp);
      const foe = F.list.filter(p => !p.down && (p.mood === 'hostile' || p.mood === 'flee'))
        .map(p => ({ p, d: p.pos.distanceTo(m.pos), v: G.los(m.pos, p.pos) })).sort((a, b) => b.v - a.v || a.d - b.d)[0];
      const js = s.jobs.filter(j => j.to === s.at && j.st === 'go');
      const got = F.list.find(p => p.role === 'target' && (p.down || p.mood === 'cornered'));
      if (foe && (foe.p.mood === 'flee' || foe.d < 30)) {
        const p = foe.p;
        if (p.mood === 'flee' && p.role === 'target' && foe.d < 1.6) { use(p.pos.x, p.pos.z); continue; }
        if (foe.v && foe.d < 24) {
          const e = .05 / skill;
          G.look(G.ang(p.pos.x - m.pos.x, p.pos.z - m.pos.z) + (Math.random() - .5) * e, -.03 + (Math.random() - .5) * e * .5);
          K.aim = p.mood === 'hostile' || foe.d < 14 ? 1 : 0; K.fire = K.aim && Math.random() < .6 * skill ? 1 : 0;
          if (p.mood === 'hostile') { K[Math.sin(T * 1.7) > 0 ? 'left' : 'right'] = 1; if (Math.random() < .02 * skill) K.dodge = 1; }
          else { K.up = 1; K.run = K.aim ? 0 : 1; }
          if (s.up.harpoon) K.line = 1;
        } else go(p.pos.x, p.pos.z, 'h' + Math.floor(T / 1.5));
      } else if (got) { if (go(got.pos.x, got.pos.z, 'got') < 1.9) use(got.pos.x, got.pos.z); }
      else if (F.duel && !F.duel.down && F.duel.mood === 'calm') { if (go(F.duel.pos.x, F.duel.pos.z, 'dax') < 2) use(F.duel.pos.x, F.duel.pos.z); }
      else {
        const near = f => F.pts.filter(f).map(q => ({ q, d: Math.hypot(q.x - m.pos.x, q.z - m.pos.z) })).sort((a, b) => a.d - b.d)[0]?.q;
        let t = null, k = ''; const j = js[0], sneaking = js.some(q => q.type === 'smuggle');
        if (j) {
          if (j.t) {
            const clue = near(q => q.k === 'clue' && q.job === j);
            if (Object.keys(j.t.known).length < 4 && clue) { t = clue; k = 'c' + clue.x; }
            else {
              const c = F.list.filter(p => !p.down && !asked.has(p) && fit(p, j) && (p.role === 'crowd' || p.role === 'target')).map(p => ({ p, d: p.pos.distanceTo(m.pos) })).sort((a, b) => a.d - b.d)[0]?.p;
              if (c) { t = c.pos; k = 'p' + Math.floor(T / 2); } else asked.clear();
            }
          } else { t = near(q => q.job === j); k = 'j' + t?.x; }
        }
        if (!t) { t = near(q => q.k === 'log'); k = 'log'; }
        if (!t) { const q = F.list.find(p => p.role === 'mate'); if (q && s.mates.length < 3 && s.cr > S.MATES[q.mate].c + 80) { t = q.pos; k = 'mate'; } }
        if (!t) { t = near(q => q.k === 'light'); k = 'light'; }
        if (!t && (s.jobs.some(q => q.st === 'done') || s.stage === 'play' && s.jobs.length < S.jobSlots(s) && boardAt !== s.day + s.at)) { t = near(q => q.k === 'board'); k = 'board'; }
        if (!t && S.WORLDS[s.at].sell.some(u => { const p = S.price(s, u); return p != null && s.cr > p + 60; })) { t = near(q => q.k === 'shop'); k = 'shop'; }
        if (!t) { t = near(q => q.k === 'ship'); k = 'ship'; }
        const frozen = sneaking && F.warden > .35 && Math.random() < .9;
        if (!frozen && go(t.x, t.z, k, sneaking ? 0 : 1) < (k === 'shop' ? 2.7 : 1.9)) use(t.x, t.z);
      }
      const was = m.pos.clone(); B.tick(step, false); T += step;
      if (K.up && was.distanceTo(m.pos) < .01) {
        if (++still > 25) { still = 0; L.jam++; (L.jamAt ??= []).length < 8 && L.jamAt.push([s.at, fk, m.pos.x.toFixed(1), m.pos.z.toFixed(1)].join(' ')); const a = Math.random() * 6.28; for (let i = 0; i < 14; i++) { G.look(a, 0); K.up = 1; B.tick(step, false); T += step; } }
      } else still = 0;
    }
    await pause();
  }
  const s = B.s; L.end = 'time'; L.mins = +(s.time / 60).toFixed(1);
  L.s = { at: s.at, day: s.day, cr: s.cr, done: s.done, tales: s.tales.length, dax: s.dax.p, jobs: s.jobs.map(j => j.type + j.st + j.to) };
  return L;
};
