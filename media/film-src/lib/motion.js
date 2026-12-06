// Tiny deterministic motion engine: everything is a pure function of time t (seconds).
const E = {
  lin: x => x,
  out3: x => 1 - Math.pow(1 - x, 3),
  in3: x => x * x * x,
  io3: x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2,
  outExpo: x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * x),
  inExpo: x => x <= 0 ? 0 : Math.pow(2, 10 * x - 10),
  ioExpo: x => x <= 0 ? 0 : x >= 1 ? 1 : x < .5 ? Math.pow(2, 20 * x - 10) / 2 : (2 - Math.pow(2, -20 * x + 10)) / 2,
  outBack: (x, s = 1.7) => 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2),
  spring: x => x >= 1 ? 1 : 1 - Math.exp(-6.5 * x) * Math.cos(11 * x),
};
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
// k(t, t0, t1, v0, v1, ease): value tweened from v0 to v1 between t0 and t1
function k(t, t0, t1, v0, v1, e = E.out3) { const p = clamp((t - t0) / (t1 - t0)); return v0 + (v1 - v0) * e(p); }
// keys(t, [[t,v,ease],...]) multi-key track; ease applies to the segment ending at that key
function keys(t, ks) {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) return k(t, ks[i - 1][0], ks[i][0], ks[i - 1][1], ks[i][1], ks[i][2] || E.out3);
  return ks[ks.length - 1][1];
}
const $ = (id) => document.getElementById(id);
function el(tag, cls, html, parent) { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; (parent || document.getElementById('stage')).appendChild(e); return e; }
function img(src, cls, parent) { const e = el('img', 'abs ' + (cls || ''), null, parent); e.src = src; return e; }
// place an element centred at (x,y) relative to stage centre with transforms
function T(e, o) {
  const { x = 0, y = 0, s = 1, sx = 1, sy = 1, r = 0, rx = 0, ry = 0, o: op = 1, blur = 0, z = 0 } = o;
  e.style.opacity = op;
  e.style.display = op <= 0.001 ? 'none' : '';
  e.style.transform = `translate(-50%,-50%) translate3d(${x}px,${y}px,${z}px) perspective(1800px) rotateX(${rx}deg) rotateY(${ry}deg) rotate(${r}deg) scale(${s * sx},${s * sy})`;
  e.style.filter = blur > 0.05 ? `blur(${blur}px)` : 'none';
}
const hide = (...es) => es.forEach(e => { e.style.opacity = 0; e.style.display = 'none'; });
// reveal text letter by letter / word by word
function splitWords(e, text) { e.innerHTML = text.split(' ').map(w => `<span class="w" style="display:inline-block;white-space:pre">${w} </span>`).join(''); return [...e.querySelectorAll('.w')]; }
function wordsIn(ws, t, t0, step = .07, dur = .45, dy = 40) {
  ws.forEach((w, i) => { const a = clamp((t - t0 - i * step) / dur); const e = E.outExpo(a); w.style.opacity = e; w.style.transform = `translateY(${(1 - e) * dy}px)`; w.style.filter = a < 1 ? `blur(${(1 - e) * 8}px)` : 'none'; });
}
function count(t, t0, t1, a, b, fmt = v => Math.round(v).toLocaleString('en-US'), e = E.outExpo) { return fmt(k(t, t0, t1, a, b, e)); }
const SCENES = [];
function scene(start, end, build) { const root = el('div', 'scene'); const draw = build(root); SCENES.push({ start, end, draw, root }); }
window.render = function (t) {
  for (const sc of SCENES) { const on = t >= sc.start && t < sc.end; sc.root.style.display = on ? '' : 'none'; if (on) sc.draw(t - sc.start, t); }
  if (window.always) window.always(t);
  if (window.CAPS) { let c = document.getElementById('cap'); if (!c) { c = document.createElement('div'); c.id = 'cap'; document.getElementById('stage').appendChild(c); }
    const off = window.VO_AT || 0; const cur = window.CAPS.find(([a, b]) => t >= a + off && t < b + off);
    c.textContent = cur ? cur[2] : ''; c.style.opacity = cur ? clamp(Math.min((t - cur[0] - off) / .12, (cur[1] + off - t) / .12)) : 0; }
};
