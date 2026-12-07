(function(){

const {Markmap} = window.markmap;
const {MAPS, UP, LINKS, TOP} = JSON.parse(document.getElementById('sm-data').textContent);
const COLORS = d3.schemeTableau10;
const base = {
  autoFit: false, duration: 500, scrollForPan: false, spacingVertical: 8, paddingX: 0,
  maxWidth: 300, initialExpandLevel: 2,
  color: n => (n.payload && n.payload.c >= 0) ? COLORS[n.payload.c % COLORS.length] : '#7a8796'
};
const R = Markmap.create('#mmR', Object.assign({}, base));
const L = Markmap.create('#mmL', Object.assign({}, base, {zoom: false, pan: false}));
const svgL = document.getElementById('mmL'), svgR = document.getElementById('mmR');
const wrapEl = document.getElementById('wrap'), xg = document.getElementById('xg');
const ag = document.getElementById('ag');
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const crumbsEl = document.getElementById('crumbs');
const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);

const store = {
  get(k){ try { return localStorage.getItem(k); } catch (e) { return null; } },
  set(k, v){ try { localStorage.setItem(k, v); } catch (e) {} }
};
let side = store.get('sm-layout') !== 'right';
const savedTheme = store.get('sm-theme');
if (savedTheme === 'dark' || savedTheme === 'light') {
  document.documentElement.setAttribute('data-theme', savedTheme);
}

const HOME = new Map();
for (const [id, tree] of Object.entries(MAPS)) {
  walk(tree, n => { if (!n.payload.portal) HOME.set(n.payload.id, {map: id, html: n.content}); });
}

let mapId = TOP, DATA = MAPS[TOP];
const savedViews = new Map();

const clone = o => JSON.parse(JSON.stringify(o));
const sleep = ms => new Promise(r => setTimeout(r, ms));
const trees = () => side ? [R, L] : [R];
const hasKids = n => !!(n.children && n.children.length);
const mapHasBranches = () => hasKids(DATA);

const wantsAll = e => isMac ? e.metaKey : e.ctrlKey;

function walk(n, fn, parent = null){
  fn(n, parent);
  (n.children || []).forEach(c => walk(c, fn, n));
}

function setFold(n, fold){ n.payload = Object.assign({}, n.payload, {fold}); }

function openOne(n){
  setFold(n, 0);
  (n.children || []).forEach(c => { if (hasKids(c)) setFold(c, 1); });
}

function zoomTo(t, ms){
  const s = d3.select(svgR);
  (ms ? s.transition().duration(ms) : s).call(R.zoom.transform, t);
}

function split(){
  const r = clone(DATA), l = clone(DATA);
  r.children = (DATA.children || []).filter((_, i) => i % 2 === 0).map(clone);
  l.children = (DATA.children || []).filter((_, i) => i % 2 === 1).map(clone);
  l.content = '<span style="visibility:hidden">' + DATA.content + '</span>';
  return [r, l];
}
function rootRect(mm){ const d = mm.state.data; return d && d.state && d.state.rect; }

function mirror(){
  const rr = rootRect(R), rl = rootRect(L);
  if (!rr || !rl) return null;
  return {reflectX: 2 * rr.x + rr.width, dy: (rr.y + rr.height) - (rl.y + rl.height)};
}
function sync(t){
  t = t || d3.zoomTransform(svgR);
  xg.setAttribute('transform', t.toString());
  ag.setAttribute('transform', t.toString());
  if (!side) return;
  const f = mirror();
  if (!f) return;
  const k = t.k, tx = t.x + k * f.reflectX, ty = t.y + k * f.dy;
  L.g.attr('transform', `translate(${tx},${ty}) scale(${-k},${k})`);
}
R.zoom.on('zoom.sync', e => { sync(e.transform); hide(); });
for (const mm of [R, L]) {
  const orig = mm.renderData.bind(mm);
  mm.renderData = async function(d){
    clearSpot();
    const p = orig(d);
    paint(mm); sync(); index(); drawLinksThroughTween();
    await p;
    paint(mm); sync(); index(); drawLinks(); respot();
  };
}

for (const mm of [R, L]) {
  mm.handleClick = (e, d) => {
    hide();
    if (wantsAll(e)) return mm.toggleNode(d, true);
    if (d.payload.fold) { openOne(d); return mm.renderData(); }
    return mm.toggleNode(d, false);
  };
}

const mirrorCentre = (mm, n) => mm === L && n === L.state.data;

function paint(mm){
  mm.g.selectAll('g.markmap-node').attr('data-id', d => d.payload.id)
    .classed('sm-mirror-centre', d => mirrorCentre(mm, d))
    .style('--c', d => d.payload.c >= 0 ? base.color(d) : null);
  place(mm);
}

// The offset goes on the foreignObject's transform attribute, from the size markmap last gave
// it, since WebKit ignores a CSS transform on a foreignObject
function place(mm){
  mm.g.selectAll('g.markmap-node>foreignObject').attr('transform', function(){
    const w = +this.getAttribute('width') || 0, h = +this.getAttribute('height') || 0;
    const c = (+this.getAttribute('x') || 0) + w / 2;
    return mm === L ? `translate(0,${h / 2}) translate(${c},0) scale(-1,1) translate(${-c},0)`
                    : `translate(0,${h / 2})`;
  });
}
for (const [mm, svg] of [[R, svgR], [L, svgL]]) {
  svg.addEventListener('click', e => {
    const fo = e.target.closest && e.target.closest('g.markmap-node>foreignObject');
    if (!fo) return;
    const d = d3.select(fo.parentNode).datum();
    if (!d) return;
    if (d.payload.portal) return goTo(d.payload.id, fo);

    if (d === mm.state.data) { if (mapHasBranches()) centerToggle(wantsAll(e)); return; }
    if (hasKids(d)) mm.handleClick(e, d);
  });
}

async function centerToggle(all){
  hide();
  const close = !R.state.data.payload.fold;
  for (const mm of trees()) {
    const root = mm.state.data;
    if (all) walk(root, n => setFold(n, close ? 1 : 0));
    else if (close) setFold(root, 1);
    else openOne(root);
  }
  await Promise.all(trees().map(mm => mm.renderData()));
  fit(true);
}

function treeBounds(){
  const a = R.state.rect;
  let x1 = a.x1, x2 = a.x2, y1 = a.y1, y2 = a.y2;
  if (side && L.state.rect) {
    const f = mirror(), b = L.state.rect;
    x1 = Math.min(x1, f.reflectX - b.x2); x2 = Math.max(x2, f.reflectX - b.x1);
    y1 = Math.min(y1, b.y1 + f.dy); y2 = Math.max(y2, b.y2 + f.dy);
  }
  return {x1, x2, y1, y2};
}
function bounds(){
  const b = treeBounds();
  for (const p of PORTAL_AT.values()) {
    b.x1 = Math.min(b.x1, p.x - 70); b.x2 = Math.max(b.x2, p.x + 70);
    b.y1 = Math.min(b.y1, p.y - PORTAL_R - 10); b.y2 = Math.max(b.y2, p.y + PORTAL_R + 10);
  }
  return b;
}
const BAR_GAP = 14;
function clearBand(){
  const r = svgR.getBoundingClientRect(), bar = document.getElementById('bar');
  const top = crumbsEl.hidden ? 0 : crumbsEl.getBoundingClientRect().bottom - r.top + BAR_GAP;
  const bottom = Math.min(r.height, bar.getBoundingClientRect().top - r.top - BAR_GAP);
  return {W: r.width, top, H: Math.max(1, bottom - top)};
}
const FIT_PAD = {top: 10, bottom: 34, side: 10};
function fit(animate = true){
  const {W, top, H} = clearBand(), b = bounds();
  b.y1 -= FIT_PAD.top; b.y2 += FIT_PAD.bottom; b.x1 -= FIT_PAD.side; b.x2 += FIT_PAD.side;
  const s = Math.min(W / (b.x2 - b.x1) * 0.92, H / (b.y2 - b.y1) * 0.92, 2);
  const x = (W - (b.x2 - b.x1) * s) / 2 - b.x1 * s;
  const y = top + (H - (b.y2 - b.y1) * s) / 2 - b.y1 * s;
  zoomTo(d3.zoomIdentity.translate(x, y).scale(s), animate ? 500 : 0);
}

function folds(){
  const out = new Map();
  for (const mm of trees()) {
    if (mm.state.data) walk(mm.state.data, n => out.set(n.payload.id, n.payload.fold || 0));
  }
  return out;
}

async function mount(two, kept, t){
  const restore = r => walk(r, n => {
    if (kept.has(n.payload.id)) setFold(n, kept.get(n.payload.id));
  });
  svgL.style.display = two ? '' : 'none';
  for (const mm of [R, L]) {
    mm.options.initialExpandLevel = kept ? -1 : base.initialExpandLevel;
    mm.options.duration = 0;
  }
  const [r, l] = two ? split() : [clone(DATA), null];
  if (kept) { restore(r); if (l) restore(l); }
  if (two) await Promise.all([R.setData(r), L.setData(l)]); else await R.setData(r);
  for (const mm of [R, L]) mm.options.duration = 500;
  paint(R); paint(L);
  if (t) zoomTo(t); else fit(false);
  index(); drawLinks();
}

let switching = false;
async function setLayout(two, animate = true){
  if (switching) return;
  switching = true;

  const kept = R.state.data ? folds() : null;
  hide(); clearSpot();
  if (animate) {
    wrapEl.style.transition = 'opacity .18s ease'; wrapEl.style.opacity = '0';
    await sleep(190);
  }
  side = two;
  store.set('sm-layout', two ? 'side' : 'right');
  const button = document.getElementById('bLayout');
  button.setAttribute('aria-pressed', two);
  button.dataset.tip = two ? 'Two-sided' : 'One-sided';
  await mount(two, kept, null);
  if (animate) {
    await sleep(20);
    wrapEl.style.transition = 'opacity .26s ease'; wrapEl.style.opacity = '1';
  }
  switching = false;
}
const scaleBy = k => d3.select(svgR).transition().duration(250).call(R.zoom.scaleBy, k);
document.getElementById('bLayout').onclick = () => setLayout(!side);
document.getElementById('bIn').onclick = () => scaleBy(1.25);
document.getElementById('bOut').onclick = () => scaleBy(0.8);
document.getElementById('bFit').onclick = () => fit(true);
// A view transition sets data-theme a frame or more after its press, so a second press inside
// that frame flips this and not the theme still on the page
let theme = null;
document.getElementById('bDark').onclick = () => {
  const root = document.documentElement;
  const was = theme ?? root.getAttribute('data-theme')
    ?? (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  const next = theme = was === 'dark' ? 'light' : 'dark';
  const apply = () => {
    root.classList.add('theming');
    root.setAttribute('data-theme', next);
    getComputedStyle(root).color;     // style the new theme while .theming is set
    requestAnimationFrame(() => requestAnimationFrame(() => root.classList.remove('theming')));
  };
  // a press inside the last transition's frame skips that transition, which still sets its
  // theme but rejects its ready promise; the catch keeps that from raising a page error
  if (document.startViewTransition && !reduce.matches) {
    document.startViewTransition(apply).ready.catch(() => {});
  } else apply();
  store.set('sm-theme', next);
};

R.zoom.filter(e => e.type !== 'wheel' && !e.button && !e.ctrlKey);
let anim = null, target = null, anchor = [0, 0], vel = [0, 0], last = null;
function stopAnim(){ if (anim) cancelAnimationFrame(anim); anim = null; }
wrapEl.addEventListener('wheel', e => {
  e.preventDefault(); e.stopPropagation(); hide();
  const cur = d3.zoomTransform(svgR);
  const unit = e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? 400 : 1;
  const rate = e.ctrlKey ? 0.012 : 0.0022;
  target = Math.min(4, Math.max(0.05, (target ?? cur.k) * Math.exp(-e.deltaY * unit * rate)));
  anchor = [e.clientX, e.clientY - svgR.getBoundingClientRect().top];
  vel = [0, 0];
  if (!anim) anim = requestAnimationFrame(stepZoom);
}, {passive: false, capture: true});
function stepZoom(){
  const t = d3.zoomTransform(svgR), k = t.k + (target - t.k) * 0.18;
  const [px, py] = anchor, f = k / t.k;
  zoomTo(d3.zoomIdentity.translate(px - (px - t.x) * f, py - (py - t.y) * f).scale(k));
  if (Math.abs(target - k) / target > 0.002) anim = requestAnimationFrame(stepZoom);
  else { anim = null; target = null; }
}
R.zoom
  .on('start.inertia', e => {
    if (!e.sourceEvent) return;
    stopAnim(); target = null; last = null; vel = [0, 0];
  })
  .on('zoom.inertia', e => {
    if (!e.sourceEvent || e.sourceEvent.type !== 'mousemove') return;
    const now = performance.now(), t = e.transform;
    if (last) {
      const dt = Math.max(1, now - last.time);
      vel = [0.8 * vel[0] + 0.2 * (t.x - last.x) / dt * 16,
             0.8 * vel[1] + 0.2 * (t.y - last.y) / dt * 16];
    }
    last = {x: t.x, y: t.y, time: now};
  })
  .on('end.inertia', e => {
    if (!e.sourceEvent || !last || performance.now() - last.time > 80) return;
    const glide = () => {
      vel = [vel[0] * 0.92, vel[1] * 0.92];
      if (Math.hypot(vel[0], vel[1]) < 0.3) { anim = null; return; }
      const t = d3.zoomTransform(svgR);
      zoomTo(d3.zoomIdentity.translate(t.x + vel[0], t.y + vel[1]).scale(t.k));
      anim = requestAnimationFrame(glide);
    };
    anim = requestAnimationFrame(glide);
  });
window.addEventListener('resize', () => sync());

let NODE_BY_ID = new Map(), EL_BY_ID = new Map(), NEAREST_SHOWN = new Map();
let DRAWN_LINKS = [], LINKS_AT = new Map();
let PORTAL_HOMES = [], PORTAL_AT = new Map();
const PORTAL_R = 15;

function index(){
  NODE_BY_ID = new Map(); EL_BY_ID = new Map(); NEAREST_SHOWN = new Map();
  for (const mm of trees()) {
    const root = mm.state.data;
    if (!root) continue;

    const open = new Map();
    walk(root, (n, parent) => {
      const id = n.payload.id;
      open.set(n, !parent || (open.get(parent) && !parent.payload.fold));
      if (mirrorCentre(mm, n)) return;
      NODE_BY_ID.set(id, {d: n, mm, parent});
      NEAREST_SHOWN.set(id, open.get(n) ? id : NEAREST_SHOWN.get(parent.payload.id));
    });
    mm.g.selectAll('g.markmap-node').each(function(d){
      if (!mirrorCentre(mm, d)) EL_BY_ID.set(d.payload.id, this);
    });
  }

  DRAWN_LINKS = []; LINKS_AT = new Map();
  const seen = new Set();
  (LINKS[mapId] || []).forEach(([f, e, h], i) => {
    if (NEAREST_SHOWN.get(f) !== f) return;
    const port = HOME.get(h).map !== mapId, b = port ? h : NEAREST_SHOWN.get(e);
    const key = f + '\n' + b;
    if (b === undefined || b === f || seen.has(key)) return;
    seen.add(key);
    const l = {i, f, e, h, b, port, key};
    DRAWN_LINKS.push(l);
    for (const id of port ? [f] : [f, b]) {
      if (!LINKS_AT.has(id)) LINKS_AT.set(id, []);
      LINKS_AT.get(id).push(l);
    }
  });
  PORTAL_HOMES = [...new Set(DRAWN_LINKS.filter(l => l.port).map(l => l.b))];

  d3.select(ag).selectAll('path.xl').data(DRAWN_LINKS, l => l.i).join('path').attr('class', 'xl')
    .attr('data-from', l => l.f).attr('data-to', l => l.e).attr('data-home', l => l.h)
    .each(function(l){ l.el = this; });
  const g = d3.select(xg);
  g.selectAll('g.xp').data(PORTAL_HOMES, h => h).join(enter => {
    const p = enter.append('g').attr('class', 'xp');
    p.append('circle').attr('class', 'po').attr('r', 17);
    p.append('circle').attr('class', 'pi').attr('r', 11);
    p.append('circle').attr('class', 'pd').attr('r', 5);
    p.append('text').attr('y', PORTAL_R + 16);
    return p;
  })
    .attr('data-home', h => h)
    .style('--pc', h => base.color(NODE_BY_ID.get(DRAWN_LINKS.find(l => l.port && l.b === h).f).d))
    .on('click', (ev, h) => { ev.stopPropagation(); jumpTo(h, ev); })
    .on('pointerenter', (ev, h) => { HOVERED_PORTALS.add(h); portalHot(h, true); })
    .on('pointerleave', (ev, h) => { HOVERED_PORTALS.delete(h); portalHot(h, false); })
    .select('text').text(h => plain(HOME.get(h).html));
  g.selectAll('circle.xh').data(DRAWN_LINKS, l => l.i).join('circle').attr('class', 'xh')
    .attr('r', 9)
    .attr('data-from', l => l.f).attr('data-to', l => l.e).each(function(l){ l.hit = this; })
    .on('click', (ev, l) => {
      ev.stopPropagation();
      if (l.port) return jumpTo(l.h, ev);
      pin = {x: ev.clientX, y: ev.clientY, id: l.e};
      openPathTo(l.e);
    });
}

function plain(html){
  const t = document.createElement('template');
  t.innerHTML = html;
  return t.content.textContent;
}

function box(id, f){
  const el = EL_BY_ID.get(id), n = NODE_BY_ID.get(id);
  if (!el || !n) return null;
  const tr = el.transform.baseVal;
  if (!tr.numberOfItems) return null;
  const m = tr.getItem(0).matrix, r = n.d.state.rect;
  if (!r || !r.width) return null;
  let x1 = m.e, x2 = m.e + r.width;
  const y = m.f + r.height + (n.mm === L && f ? f.dy : 0);
  if (n.mm === L) {
    if (!f) return null;
    [x1, x2] = [f.reflectX - x2, f.reflectX - x1];
  }
  return {x1, x2, y};
}
function portBox(h){
  const p = PORTAL_AT.get(h);
  return p ? {x1: p.x - PORTAL_R, x2: p.x + PORTAL_R, y: p.y} : null;
}

function curve(A, B){
  let ps = 1, qs = -1;
  if (B.x2 < A.x1) { ps = -1; qs = 1; } else if (B.x1 <= A.x2) qs = 1;
  const p = [ps > 0 ? A.x2 : A.x1, A.y], q = [qs > 0 ? B.x2 : B.x1, B.y];
  const dx = Math.max(40, Math.abs(q[0] - p[0]) / 2);
  return [p, [p[0] + ps * dx, p[1]], [q[0] + qs * dx, q[1]], q];
}

const CURVE_STEPS = 48, ARROW_GAP = 7, ARROW_HALF = 1.6, ARROW_WING = 1.4;
function sample([p0, p1, p2, p3]){
  const pts = [], run = [0];
  for (let i = 0; i <= CURVE_STEPS; i++) {
    const t = i / CURVE_STEPS, u = 1 - t;
    const a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t;
    pts.push([a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
              a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]]);
    if (i) run.push(run[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  }
  return {pts, run};
}

function arrows({pts, run}, off){
  const out = [], len = run[CURVE_STEPS], n = v => v.toFixed(1);
  for (let s = off + 4, i = 1; s < len - 2; s += ARROW_GAP) {
    while (i < CURVE_STEPS && run[i] < s) i++;
    const [ax, ay] = pts[i - 1], [bx, by] = pts[i], step = run[i] - run[i - 1] || 1;
    const k = (s - run[i - 1]) / step, ux = (bx - ax) / step, uy = (by - ay) / step;
    const x = ax + (bx - ax) * k, y = ay + (by - ay) * k;
    const cx = x - ux * ARROW_HALF, cy = y - uy * ARROW_HALF;
    out.push(`M${n(x + ux * ARROW_HALF)},${n(y + uy * ARROW_HALF)}`
             + `L${n(cx - uy * ARROW_WING)},${n(cy + ux * ARROW_WING)}`
             + `L${n(cx + uy * ARROW_WING)},${n(cy - ux * ARROW_WING)}Z`);
  }
  return out.join('');
}

const APART = 110, RIM_PAD = 130, BOX_DROP = 30;
function rimAt({cx, cy, rx, ry}, cwFromLeftMid){
  const P = 4 * (rx + ry);
  let s = (((cwFromLeftMid - ry) % P) + P) % P;
  if (s < 2 * rx) return {x: cx - rx + s, y: cy - ry};
  if ((s -= 2 * rx) < 2 * ry) return {x: cx + rx, y: cy - ry + s};
  if ((s -= 2 * ry) < 2 * rx) return {x: cx + rx - s, y: cy + ry};
  return {x: cx - rx, y: cy + ry - (s - 2 * rx)};
}
function rimOn({rx, ry}, dx, dy){
  const k = 1 / (Math.max(Math.abs(dx) / rx, Math.abs(dy) / ry) || 1), x = dx * k, y = dy * k;
  const lr = Math.abs(dx) / rx >= Math.abs(dy) / ry;
  const s = lr ? (dx >= 0 ? 2 * rx + ry + y : 4 * rx + 3 * ry - y)
               : (dy < 0 ? rx + x : 3 * rx + 2 * ry - x);
  return (s + ry) % (4 * (rx + ry));
}

function placePorts(f){
  PORTAL_AT = new Map();
  if (!PORTAL_HOMES.length) return;

  const {x1, x2, y1, y2} = treeBounds();
  const rim = {cx: (x1 + x2) / 2, cy: (y1 + y2 + BOX_DROP) / 2,
               rx: (x2 - x1) / 2 + RIM_PAD, ry: (y2 + BOX_DROP - y1) / 2 + RIM_PAD};
  const want = [];
  for (const h of PORTAL_HOMES) {
    let sx = 0, sy = 0, k = 0;
    for (const l of DRAWN_LINKS) {
      const A = l.port && l.b === h ? box(l.f, f) : null;
      if (A) { sx += (A.x1 + A.x2) / 2; sy += A.y; k++; }
    }
    if (k) want.push({h, s: rimOn(rim, sx / k - rim.cx, sy / k - rim.cy)});
  }
  spread(want, 4 * (rim.rx + rim.ry));
  for (const w of want) PORTAL_AT.set(w.h, rimAt(rim, w.s));
}

function spread(want, P){
  const n = want.length, step = Math.min(APART, P / n);
  if (!n) return;
  want.sort((A, B) => A.s - B.s);
  const gap = i => (i + 1 < n ? want[i + 1].s : want[0].s + P) - want[i].s;
  let cut = n - 1;
  for (let i = 0; i < n - 1; i++) if (gap(i) > gap(cut)) cut = i;
  const line = [...want.slice(cut + 1), ...want.slice(0, cut + 1)];
  const at = line.map((w, i) => w.s - (i < n - 1 - cut ? P : 0));
  const half = c => (c.k - 1) * step / 2;
  const clusters = [];
  for (let i = 0; i < n; i++) {
    clusters.push({sum: at[i], k: 1});
    for (let A, B; clusters.length > 1; ) {
      A = clusters[clusters.length - 2]; B = clusters[clusters.length - 1];
      if (B.sum / B.k - half(B) - (A.sum / A.k + half(A)) >= step) break;
      clusters.splice(-2, 2, {sum: A.sum + B.sum, k: A.k + B.k});
    }
  }
  const first = clusters[0], last = clusters[clusters.length - 1];
  const meetsAcrossCut =
    last.sum / last.k + half(last) - (first.sum / first.k - half(first)) > P - step;
  let i = 0;
  for (const c of meetsAcrossCut ? [{sum: at.reduce((a, b) => a + b, 0), k: n}] : clusters) {
    for (let j = 0; j < c.k; j++) line[i++].s = c.sum / c.k - half(c) + j * step;
  }
}

function drawLinks(){
  const f = side ? mirror() : null;
  placePorts(f);
  d3.select(xg).selectAll('g.xp').each(function(h){
    const p = PORTAL_AT.get(h);
    if (!p) return this.setAttribute('display', 'none');
    this.removeAttribute('display');
    this.setAttribute('transform', `translate(${p.x},${p.y})`);
  });
  for (const l of DRAWN_LINKS) {
    const A = box(l.f, f), B = l.port ? portBox(l.b) : box(l.b, f);
    if (!A || !B) { l.el.removeAttribute('d'); l.line = null; continue; }
    const c = curve(A, B);
    l.line = sample(c);
    l.el.setAttribute('d', arrows(l.line, motion(l).off));
    l.hit.setAttribute('cx', c[3][0]); l.hit.setAttribute('cy', c[3][1]);
  }
}

let followUntil = 0, following = false;
function drawLinksThroughTween(){
  followUntil = performance.now() + R.options.duration + 80;
  if (following) return;
  following = true;
  const step = () => {
    drawLinks();
    if (performance.now() < followUntil) requestAnimationFrame(step); else following = false;
  };
  requestAnimationFrame(step);
}

async function openPathTo(id){
  const n = NODE_BY_ID.get(id);
  if (!n) return;
  let changed = false;
  for (let p = n.parent; p; p = NODE_BY_ID.get(p.payload.id).parent) {
    if (p.payload.fold) { setFold(p, 0); changed = true; }
  }
  if (changed) await n.mm.renderData();
  const el = EL_BY_ID.get(id);
  if (el) spotlight(el, NODE_BY_ID.get(id).mm);
}

const chevron = document.getElementById('chevron').content.firstElementChild;
function crumbs(){
  const chain = [];
  for (let id = mapId; id != null; id = UP[id][0]) chain.unshift(id);
  crumbsEl.hidden = Object.keys(MAPS).length < 2;
  crumbsEl.replaceChildren();
  chain.forEach((id, i) => {
    if (i) crumbsEl.append(chevron.cloneNode(true));
    const last = i === chain.length - 1, el = document.createElement(last ? 'span' : 'button');
    el.textContent = UP[id][1];
    if (!last) el.onclick = () => goTo(id);
    crumbsEl.append(el);
  });
}

let moving = false;
async function goTo(id, from, pop){
  if (moving || switching || id === mapId || !MAPS[id]) return;
  moving = true;
  hide(); clearSpot();
  savedViews.set(mapId, {kept: folds(), t: d3.zoomTransform(svgR)});
  let down = false;
  for (let m = UP[id][0]; m != null; m = UP[m][0]) if (m === mapId) down = true;
  const r = from ? from.getBoundingClientRect() : null;
  wrapEl.style.transformOrigin = r ? `${r.left + r.width / 2}px ${r.top + r.height / 2}px`
                                   : '50% 50%';
  wrapEl.style.transition = 'transform .22s ease-in, opacity .22s ease-in';
  wrapEl.style.transform = `scale(${down ? 1.8 : 0.6})`; wrapEl.style.opacity = '0';
  await sleep(230);
  wrapEl.style.transition = 'none'; wrapEl.style.transform = 'none';
  wrapEl.style.transformOrigin = '50% 50%';
  mapId = id; DATA = MAPS[id];

  pin = null;
  const was = savedViews.get(id);
  await mount(side, was ? was.kept : null, was ? was.t : null);
  crumbs();
  wrapEl.style.transform = `scale(${down ? 0.6 : 1.4})`;
  void wrapEl.offsetWidth;
  wrapEl.style.transition = 'transform .26s ease-out, opacity .26s ease-out';
  wrapEl.style.transform = ''; wrapEl.style.opacity = '1';
  if (!pop) { try { history.pushState({sm: id}, ''); } catch (e) {} }
  moving = false;
}

async function jumpTo(h, ev){
  await goTo(HOME.get(h).map);
  await sleep(300);
  pin = {x: ev.clientX, y: ev.clientY, id: h};
  await openPathTo(h);
}
window.addEventListener('popstate', e => {
  const id = e.state && e.state.sm;
  if (id) goTo(id, null, true);
});

const hc = document.getElementById('hc');
let cur = null, HOT = [];

const SPOT_RELEASE_MS = 450;
let release;
function cancelRelease(){ clearTimeout(release); }

let pin = null;
const PIN_SLOP = 6;
function keepOrDropPin(e){
  if (!pin) return false;
  if (Math.hypot(e.clientX - pin.x, e.clientY - pin.y) < PIN_SLOP) return true;
  pin = null;
  if (!(e.target.closest && e.target.closest('g.markmap-node'))) { hide(); clearSpot(); }
  return false;
}
function respot(){
  const el = pin && EL_BY_ID.get(pin.id);
  if (el) spotlight(el, NODE_BY_ID.get(pin.id).mm);
}
function hide(){ hc.classList.remove('on'); cur = null; }
function spotlight(g, mm){
  cancelRelease();
  const d = d3.select(g).datum(), path = new Set();
  for (let n = d; n; n = (NODE_BY_ID.get(n.payload.id) || {}).parent) path.add(n);
  for (const t of [R, L]) {
    const root = t.state.data;
    t.g.selectAll('g.markmap-node').classed('lit', n => (t === mm && path.has(n)) || n === root);
    t.g.selectAll('path.markmap-link').classed('lit', l => t === mm && path.has(l.target));
  }
  lightLinks(path, mm.state.data);
  wrapEl.classList.add('spot');
}

function lightLinks(path, root){
  for (const el of HOT) el.classList.remove('hot');
  HOT = [];
  for (const n of path) {
    if (n === root) continue;
    for (const l of LINKS_AT.get(n.payload.id) || []) { l.el.classList.add('hot'); HOT.push(l.el); }
  }
  heat();
}

function clearSpot(){
  cancelRelease();
  wrapEl.classList.remove('spot');
  for (const el of HOT) el.classList.remove('hot');
  HOT = [];
  for (const h of HOVERED_PORTALS) portalHot(h, true);
  heat();
}

const HOVERED_PORTALS = new Set();
function portalHot(h, on){
  for (const l of DRAWN_LINKS) {
    if (!l.port || l.b !== h) continue;
    l.el.classList.toggle('hot', on);
    if (on) HOT.push(l.el);
  }
  heat();
}

const SLIDE = {top: 40, stop: 0.5}, TURN = {top: 260, stop: 2};
const LMOT = new Map(), SPIN = new Map();
let ticking = false;
const motion = l => LMOT.get(l.key) || LMOT.set(l.key, {off: 0, v: 0, on: false}).get(l.key);

function heat(){
  const lit = new Set();
  for (const l of DRAWN_LINKS) {
    const on = motion(l).on = l.el.classList.contains('hot');
    if (l.port && on) lit.add(l.b);
  }
  d3.select(xg).selectAll('g.xp').each(function(h){
    const on = HOVERED_PORTALS.has(h) || lit.has(h);
    if (!on && !SPIN.has(this)) return;
    const st = SPIN.get(this) || {a: this.angle || 0, v: 0, rings: this.querySelectorAll('circle')};
    st.on = on;
    SPIN.set(this, st);
  });
  tick();
}

function ease(st, kind, dt){
  const want = st.on && !reduce.matches ? kind.top : 0;
  st.v += (want - st.v) * (1 - Math.exp(-(st.on ? 2.2 : 1.6) * dt));
  if (!want && st.v < kind.stop) st.v = 0;
  return st.v > 0 || want > 0;
}

function tick(){
  if (ticking) return;
  ticking = true;
  let last = performance.now();
  const step = now => {
    const dt = Math.max(0, Math.min(0.05, (now - last) / 1000));
    last = now;
    let busy = false;
    for (const l of DRAWN_LINKS) {
      const st = motion(l);
      if (!ease(st, SLIDE, dt)) continue;
      busy = true;
      st.off = (st.off + st.v * dt) % ARROW_GAP;
      if (l.line) l.el.setAttribute('d', arrows(l.line, st.off));
    }
    for (const [g, st] of SPIN) {
      if (!ease(st, TURN, dt)) { g.angle = st.a; SPIN.delete(g); continue; }
      busy = true;
      st.a = (st.a + st.v * dt) % 360;
      st.rings[0].setAttribute('transform', `rotate(${st.a})`);
      st.rings[1].setAttribute('transform', `rotate(${-st.a * 1.6})`);
    }
    if (busy) requestAnimationFrame(step); else ticking = false;
  };
  requestAnimationFrame(step);
}

function onOver(e, isLeft){
  if (keepOrDropPin(e)) return;
  const g = e.target.closest && e.target.closest('g.markmap-node');
  if (!g) return;
  const d = d3.select(g).datum();
  if (!d) return;
  spotlight(g, isLeft ? L : R);

  if (!d.payload.card) { hide(); return; }
  if (g === cur) return;
  cur = g;
  g.querySelector('foreignObject').style.cursor = 'help';
  hc.innerHTML = d.payload.card;
  hc.style.setProperty('--bold', base.color(d));
  placeCard(g.getBoundingClientRect(), isLeft);
  hc.classList.add('on');
}
const CARD_GAP = 16, CARD_MARGIN = 12;
function placeCard(r, isLeft){
  const w = hc.offsetWidth, m = CARD_MARGIN;
  const out  = isLeft ? r.left - CARD_GAP - w : r.right + CARD_GAP;
  const back = isLeft ? r.right + CARD_GAP : r.left - CARD_GAP - w;
  const fits = x => x >= m && x + w <= innerWidth - m;
  const x = fits(out) ? out : fits(back) ? back : Math.max(m, Math.min(out, innerWidth - m - w));
  hc.style.left = x + 'px'; hc.style.top = '0px';
  const h = hc.getBoundingClientRect().height;
  const y = Math.max(m, Math.min(r.top + r.height / 2 - h / 2, innerHeight - m - h));
  hc.style.top = y + 'px';
}
function onOut(e){
  if (keepOrDropPin(e)) return;
  const to = e.relatedTarget, g = e.target.closest && e.target.closest('g.markmap-node');
  const toG = to && to.closest ? to.closest('g.markmap-node') : null;
  if (toG === g) return;
  if (toG) { hide(); return; }
  cancelRelease();
  release = setTimeout(() => { hide(); clearSpot(); }, SPOT_RELEASE_MS);
}
svgR.addEventListener('mouseover', e => onOver(e, false)); svgR.addEventListener('mouseout', onOut);
svgL.addEventListener('mouseover', e => onOver(e, true)); svgL.addEventListener('mouseout', onOut);
svgR.addEventListener('mousedown', () => { hide(); clearSpot(); });
document.addEventListener('pointermove', keepOrDropPin);

try { history.replaceState({sm: TOP}, ''); } catch (e) {}
crumbs();
setLayout(side, false);
})();
