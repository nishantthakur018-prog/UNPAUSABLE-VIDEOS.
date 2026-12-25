import * as E from './engine.js'; import * as Wd from './worlds.js';
const q = new URLSearchParams(location.search);
try {
  await Promise.all(['400 20px SG', '500 20px SG', '700 20px SG', '400 20px IN', '600 20px IN', '400 20px PM', '500 20px PM'].map(f => document.fonts.load(f)));
  await E.loadCues(); const T = '../assets/tex/';
  await Promise.all([E.loadTex('print', T + 'printout.jpg'), E.loadTex('wow', T + 'printout_wow.jpg'), E.loadTex('earth', T + 'earth-blue-marble.jpg'), E.loadTex('night', T + 'earth-night.jpg'), E.loadTex('topo', T + 'earth-topology.png', 0)]);
  E.img.pen = await (await fetch(T + 'pen.json')).json();
  const need = (await (await fetch('plates.json')).json()); for (const p of need) await E.loadPlate(p.n, p.ink);
  await Wd.field(); Wd.globe(); Wd.room(); Wd.paper(); Wd.dishes(); Wd.space();
  for (const m of ['shots1', 'shots2', 'shots3']) await import(`./${m}.js`);
  E.SHOTS.sort((a, b) => a.a - b.a); const S = E.SHOTS, D = E.TL.dur; S.forEach((s, i) => s.b = i + 1 < S.length ? S[i + 1].a : D);
  window.DUR = D; window.EV = E.EV.sort((a, b) => a.t - b.t); window.SHOTS = S.map(s => ({ id: s.id, a: s.a, b: s.b }));
  window.render = t => { let i = S.length - 1; while (i > 0 && S[i].a > t + 1e-6) i--; const s = S[i]; E.clear(); const o = s.fn(t - s.a, s.b - s.a, t) || {}; E.finish(o); if (o.post) o.post(); };
  window.grab = (t, k = .93) => { window.render(t); return E.cv.toDataURL('image/jpeg', k).slice(23); };
  window.READY = true;
  if (q.has('play')) { const a = new Audio('../audio/mix.wav'), t0 = +(q.get('t') || 0); addEventListener('click', () => { a.currentTime = t0; a.play(); }, { once: true }); const f = () => { window.render(Math.min(D - .01, a.paused ? t0 : a.currentTime)); requestAnimationFrame(f); }; f(); }
} catch (e) { window.ERR = String(e && e.stack || e); console.error(e); }
