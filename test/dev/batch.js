// many whole runs in a row: await batchBot(runs, skill, secondsEach, wallClockMs)
window.batchBot = async (n, skill = 1, sec = 6000, wall = 16000) => {
  while (!window.BTR?.ready) await new Promise(r => setTimeout(r, 200)); const { S, E, G, F } = BTR, all = window.runs ??= [], t0 = performance.now(); BTR.hold = 1;
  for (let i = 0; i < n && performance.now() - t0 < wall; i++) {
    const s = BTR.s = S.newRun(); BTR.G.shot(null); BTR.close(); await BTR.arrive('land');
    const j = s.board.caldrith.find(x => x.first); if (j) { S.take(s, j); G.place(j); }
    let r; try { r = await runBot(sec, skill); } catch (e) { r = { end: 'CRASH ' + e.stack.slice(0, 300) }; }
    r.skill = skill; all.push(r); delete r.trail0;
    await new Promise(z => setTimeout(z, 30));
  }
  return sum(all.filter(r => r.skill === skill));
};
window.sum = a => {
  const ok = a.filter(r => r.s), avg = f => +(ok.reduce((x, r) => x + (f(r) || 0), 0) / Math.max(1, ok.length)).toFixed(1), c = {};
  for (const r of a) c[r.end] = (c[r.end] || 0) + 1; const by = {}; for (const r of ok) for (const k in r.by) by[k] = (by[k] || 0) + r.by[k];
  return JSON.stringify({ runs: a.length, ends: c, mins: ok.map(r => r.mins), avgMins: avg(r => r.mins), falls: avg(r => r.falls), low: ok.map(r => +(r.low || 0).toFixed(2)), hunts: avg(r => r.hunts), wrong: avg(r => r.s.wrong), done: avg(r => r.s.done), dax: avg(r => r.s.dax), cr: avg(r => r.s.cr), up: avg(r => r.s.up), mates: avg(r => r.s.mates), tales: avg(r => r.s.tales), jam: avg(r => r.jam), stuck: avg(r => r.stuck), poor: avg(r => r.poor), shift: avg(r => r.shift), by, stuckAt: ok.flatMap(r => r.stuckAt || []).slice(0, 6), jamAt: ok.flatMap(r => (r.jamAt || []).slice(0, 2)).slice(0, 10), fell: ok.flatMap(r => r.fellAt || []).slice(0, 14) });
};
