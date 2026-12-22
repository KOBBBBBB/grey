// Pun Kalendar - "Zašto Jaroslava ima pun kalendar" (30.7 s voice, 33 s video)
// Likovi: LJU (edukator bez sistema), JAR (edukatorka sa sistemom), KALENDAR (maskota). Vremena su sekunde glasa.
const BLUE = '#2B4BFF', LIME = '#C8FF2E', NAVY = '#0A0F2C', PALE = '#DDE4FF', RED = '#D90429', GREY = '#6b7280';
const SHOTS = [];

// ---------- stalni likovi ----------
const LJU = { build: 'athletic', outfit: 'tee', cols: ['#6b7280', '#6b7280'], hair: 'curls', hairCol: 'darkBrown' };
const JAR = { build: 'slim', outfit: 'tee', cols: [BLUE, BLUE], hair: 'ponytail', hairCol: 'chestnut' };
const CLIENTS = [
  { build: 'athletic', outfit: 'hoodie', cols: ['#e8590c', '#e8590c'], hair: 'crop', hairCol: 'black' },
  { build: 'curvy', outfit: 'dress', cols: ['#d6336c', '#d6336c'], hair: 'bob', hairCol: 'blonde' },
  { build: 'broad', outfit: 'shirt', cols: ['#2f9e6b', '#eef1f5'], hair: 'buzz', hairCol: 'brown', beard: 'short', skin: 'tan' },
  { build: 'petite', outfit: 'knit', cols: ['#7048e8', '#7048e8'], hair: 'longWavy', hairCol: 'auburn' },
];
const C = (base, extra) => Object.assign({}, base, extra);
const fig = (o) => castFig(ctxG, o);
let ctxG = null;
const STAND = { L: [.12, -.05], R: [.12, -.05] };
const HANG = { L: [.3, -.12], R: [.3, -.12] };
const walkLegs = (t, sp = 9, amp = .55) => ({ L: [Math.sin(t * sp) * amp + .05, -Math.max(0, Math.sin(t * sp + 1)) * .7], R: [-Math.sin(t * sp) * amp + .05, -Math.max(0, -Math.sin(t * sp + 1)) * .7] });
const walkArms = (t, sp = 9, amp = .6) => ({ L: [.3 - Math.sin(t * sp) * amp, -.3], R: [.3 + Math.sin(t * sp) * amp, -.3] });
const phoneProp = (ctx, k, p) => { if (k !== 'R') return; ctx.save(); ctx.translate(p[0] + .005, p[1] - .02); ctx.rotate(-.12);
  ctx.beginPath(); ctx.roundRect(-.034, -.07, .068, .11, .012); ctx.fillStyle = '#222'; ctx.fill();
  ctx.beginPath(); ctx.roundRect(-.027, -.061, .054, .09, .008); ctx.fillStyle = '#7fd0ff'; ctx.fill(); ctx.restore(); };
const BREATH = t => Math.sin(t * 2.2) * .004;

// ---------- pomocno crtanje ----------
const pt = (lt, t0, d = .3) => backOut(inv(t0, t0 + d, lt));   // pop-in 0..1
const fadeIn = (lt, t0, d = .2) => inv(t0, t0 + d, lt);
function zoomAt(ctx, z, cx, cy) { ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-cx, -cy); }
function room(ctx, o = {}) {
  const wall = o.wall || '#EEF1FF', floor = o.floor || '#C9D2FF', fy = o.fy || 1120;
  ctx.fillStyle = wall; ctx.fillRect(-200, -200, W + 400, fy + 200);
  if (o.wall2) { const g = ctx.createLinearGradient(0, 0, 0, fy); g.addColorStop(0, o.wall2); g.addColorStop(1, wall); ctx.fillStyle = g; ctx.fillRect(-200, -200, W + 400, fy + 200); }
  ctx.fillStyle = floor; ctx.fillRect(-200, fy, W + 400, H + 400);
  ctx.fillStyle = 'rgba(0,0,0,.08)'; ctx.fillRect(-200, fy, W + 400, 10);
}
function bubble(ctx, x, y, str, o = {}) {
  const sz = o.size || 44; ctx.save(); ctx.font = `700 ${sz}px Poppins`; const w = ctx.measureText(str).width + 64, h = sz * 1.7;
  const s = o.s == null ? 1 : o.s; ctx.translate(x, y); ctx.scale(s, s); ctx.globalAlpha = (o.a == null ? 1 : o.a);
  const tx = o.tail == null ? -w * .3 : o.tail, up = o.tailUp ? -1 : 1;
  ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, h / 2);
  if (!o.noTail) { ctx.moveTo(tx - 16, up * h / 2 - up * 2); ctx.lineTo(tx + 6, up * (h / 2 + 30)); ctx.lineTo(tx + 26, up * h / 2 - up * 2); }
  ctx.fillStyle = o.fill || '#fff'; ctx.fill(); ctx.lineWidth = 6; ctx.strokeStyle = INK; ctx.lineJoin = 'round'; ctx.stroke();
  // cover the tail seam
  ctx.beginPath(); ctx.roundRect(-w / 2 + 4, -h / 2 + 4, w - 8, h - 8, h / 2 - 4); ctx.fillStyle = o.fill || '#fff'; ctx.fill();
  text(ctx, str, 0, 2, sz, o.col || INK, null, 0, 'Poppins', 700); ctx.restore(); return w;
}
function pill(ctx, x, y, str, fill, col, size = 40, s = 1, a = 1) {
  ctx.save(); ctx.font = `700 ${size}px Poppins`; const w = ctx.measureText(str).width + 56, h = size * 1.6;
  ctx.translate(x, y); ctx.scale(s, s); ctx.globalAlpha = a; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, h / 2); ctx.fillStyle = fill; ctx.fill();
  ctx.lineWidth = 5; ctx.strokeStyle = INK; ctx.stroke(); text(ctx, str, 0, 2, size, col, null, 0, 'Poppins', 700); ctx.restore();
}
// kalendarska tabla: cols x rows, "filled" = broj popunjenih polja (realan), lt za pop
const AV = ['#e8590c', '#d6336c', '#2f9e6b', '#7048e8', '#f2b705', '#0ca678', '#1c7ed6', '#f76707'];
function calBoard(ctx, x, y, w, h, filled, o = {}) {
  const cols = o.cols || 5, rows = o.rows || 4, hd = h * .2;
  ctx.save(); ctx.translate(x, y);
  ctx.beginPath(); ctx.roundRect(-w / 2, 0, w, h, 34); ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = 9; ctx.strokeStyle = INK; ctx.stroke();
  ctx.save(); ctx.beginPath(); ctx.roundRect(-w / 2, 0, w, h, 34); ctx.clip(); ctx.fillStyle = BLUE; ctx.fillRect(-w / 2, 0, w, hd); ctx.restore();
  ctx.beginPath(); ctx.roundRect(-w / 2, 0, w, h, 34); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-w / 2, hd); ctx.lineTo(w / 2, hd); ctx.lineWidth = 7; ctx.stroke();
  [-w * .26, w * .26].forEach(rx => { ctx.beginPath(); ctx.roundRect(rx - 10, -26, 20, 56, 10); ctx.fillStyle = o.ring || LIME; ctx.fill(); ctx.lineWidth = 6; ctx.stroke(); });
  if (o.title) text(ctx, o.title, 0, hd / 2 + 2, hd * .46, '#fff', null, 0, 'Poppins', 700);
  const gx = w - 56, gy = h - hd - 40, cw = gx / cols, ch = gy / rows;
  let n = 0;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++, n++) {
    const px = -gx / 2 + c * cw + cw / 2, py = hd + 24 + r * ch + ch / 2;
    const f = clamp(filled - n);                         // 0..1 for this cell
    ctx.beginPath(); ctx.roundRect(px - cw * .42, py - ch * .42, cw * .84, ch * .84, 12);
    ctx.fillStyle = f > 0 && !o.faces ? LIME : PALE; ctx.fill(); ctx.lineWidth = 5; ctx.strokeStyle = INK; ctx.stroke();
    if (f > 0 && o.faces) { const k = backOut(clamp(f * 2)); avatar(ctx, px, py, Math.min(cw, ch) * .34 * k, AV[n % AV.length]); }
    else if (f > 0) { const k = backOut(clamp(f * 2)); ctx.save(); ctx.translate(px, py); ctx.scale(k, k);
      ctx.beginPath(); ctx.moveTo(-cw * .17, 0); ctx.lineTo(-cw * .04, ch * .16); ctx.lineTo(cw * .2, -ch * .16); ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = INK; ctx.stroke(); ctx.restore(); }
    else if (o.dust) { ctx.beginPath(); ctx.moveTo(px - 10, py - 10); ctx.lineTo(px + 10, py + 10); ctx.moveTo(px + 10, py - 10); ctx.lineTo(px - 10, py + 10); ctx.lineWidth = 4; ctx.strokeStyle = '#b6bfe6'; ctx.stroke(); }
  }
  ctx.restore();
}
// maskota KALENDAR
function drawCal(ctx, o) {
  const { x, y, s = 400, rot = -.1, fill = 9, look = [0, 0], blink = 0, wink = 0, mouth = 'smile', armL = 2.2, armR = 2.2, hop = 0, bob = 0 } = o;
  ctx.save(); ctx.translate(x, y); ctx.scale(s / 560, s / 560);
  ctx.fillStyle = 'rgba(30,20,40,.2)'; ctx.beginPath(); ctx.ellipse(0, 0, 170, 22, 0, 0, TAU); ctx.fill();
  ctx.translate(0, -hop - 275 + bob);
  ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = INK; ctx.lineWidth = 15;
  // noge
  [[-60, 1], [60, -1]].forEach(([lx, sd]) => { const ph = o.legs ? Math.sin(o.legs + sd) * 28 : 0; ctx.beginPath(); ctx.moveTo(lx, 200); ctx.lineTo(lx + ph + sd * -14, 275 - Math.abs(ph) * .1); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(lx + ph + sd * -14 + sd * -10, 278, 30, 14, 0, 0, TAU); ctx.fillStyle = INK; ctx.fill(); });
  // ruke (ugao od "dole", + znaci prema spolja)
  [[-1, armL], [1, armR]].forEach(([sx, ang]) => { const bx = sx * 188, by = -10, hx = bx + sx * Math.sin(ang) * 125, hy = by - Math.cos(ang) * 125;
    ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(hx, hy); ctx.stroke(); ctx.beginPath(); ctx.arc(hx, hy, 17, 0, TAU); ctx.fillStyle = INK; ctx.fill(); });
  ctx.rotate(rot);
  // telo
  ctx.beginPath(); ctx.roundRect(-190, -210, 380, 420, 38); ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = 13; ctx.stroke();
  ctx.save(); ctx.beginPath(); ctx.roundRect(-190, -210, 380, 420, 38); ctx.clip(); ctx.fillStyle = BLUE; ctx.fillRect(-200, -220, 400, 120); ctx.restore();
  ctx.beginPath(); ctx.roundRect(-190, -210, 380, 420, 38); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-190, -100); ctx.lineTo(190, -100); ctx.lineWidth = 10; ctx.stroke();
  [-90, 90].forEach(rx => { ctx.beginPath(); ctx.roundRect(rx - 13, -252, 26, 72, 13); ctx.fillStyle = LIME; ctx.fill(); ctx.lineWidth = 9; ctx.stroke(); });
  for (let r = 0; r < 3; r++) for (let k = 0; k < 4; k++) { const n = r * 4 + k, f = clamp(fill - n);
    ctx.beginPath(); ctx.roundRect(-160 + k * 80, -70 + r * 70, 66, 56, 12); ctx.fillStyle = f > 0 ? LIME : PALE; ctx.fill(); ctx.lineWidth = 6; ctx.stroke(); }
  // lice
  [-55, 55].forEach((ex, i) => { const closed = blink || (wink && i === 1);
    if (closed) { ctx.beginPath(); ctx.arc(ex, -152, 22, .15, Math.PI - .15); ctx.lineWidth = 8; ctx.stroke(); return; }
    ctx.beginPath(); ctx.arc(ex, -152, 28, 0, TAU); ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = 7; ctx.stroke();
    ctx.beginPath(); ctx.arc(ex + look[0] * 11, -152 + look[1] * 11, 12, 0, TAU); ctx.fillStyle = INK; ctx.fill(); });
  if (mouth === 'o') { ctx.beginPath(); ctx.ellipse(0, -118, 14, 18, 0, 0, TAU); ctx.fillStyle = INK; ctx.fill(); }
  else if (mouth === 'grin') { ctx.beginPath(); ctx.arc(0, -134, 34, .1, Math.PI - .1); ctx.closePath(); ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = 7; ctx.stroke(); }
  else { ctx.beginPath(); ctx.arc(0, -128, 26, .25, Math.PI - .25); ctx.lineWidth = 8; ctx.stroke(); }
  ctx.restore();
}
function confetti(ctx, t0, lt, n = 26, seed = 4) {
  const R = rng(seed); const cols = [LIME, BLUE, '#fff', '#ffd23a']; const k = lt - t0; if (k < 0) return;
  for (let i = 0; i < n; i++) { const a = R() * TAU, v = 260 + R() * 520, g = 900; const x = 540 + Math.cos(a) * v * k, y = 640 + Math.sin(a) * v * k * .8 + g * k * k * .5;
    ctx.save(); ctx.translate(x, y); ctx.rotate(R() * 6 + k * 6); ctx.globalAlpha = clamp(1.2 - k * .7); ctx.fillStyle = cols[i % 4]; ctx.fillRect(-9, -5, 18, 10); ctx.restore(); }
}
function sweatDrops(ctx, x, y, t, s = 1) { for (let i = 0; i < 2; i++) { const k = (t * 1.6 + i * .5) % 1; sweat(ctx, x + i * 40 * s, y + k * 70 * s, 26 * s, 1 - k); } }
function avatar(ctx, x, y, r, col, a = 1, mood = 0) {
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.beginPath(); ctx.arc(0, 0, r, 0, TAU); ctx.fillStyle = col; ctx.fill(); ctx.lineWidth = 6; ctx.strokeStyle = INK; ctx.stroke();
  [-1, 1].forEach(sd => { ctx.beginPath(); ctx.arc(sd * r * .32, -r * .1, r * .09, 0, TAU); ctx.fillStyle = INK; ctx.fill(); });
  ctx.beginPath(); ctx.arc(0, r * .15 + mood * r * .1, r * .3, mood ? Math.PI + .5 : .4, mood ? -.5 : Math.PI - .4); ctx.lineWidth = 5; ctx.stroke(); ctx.restore();
}
function spark(ctx, x, y, r, t, rot = 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(1 + .1 * Math.sin(t * 8), 1 + .1 * Math.sin(t * 8)); ctx.beginPath();
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, rr = i % 2 ? r * .35 : r; ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } ctx.closePath(); ctx.fillStyle = LIME; ctx.fill(); ctx.lineWidth = 5; ctx.strokeStyle = INK; ctx.stroke(); ctx.restore(); }

// 0 - HOOK: pitanje u podeljenom kadru (0.0 - 3.75)
SHOTS.push({ start: 0, end: 5.3, tr: 'whip', draw(ctx, lt, t) {
  ctxG = ctx; const z = 1 + lt * .02;
  ctx.fillStyle = '#EEF1FF'; ctx.fillRect(-100, -300, W + 200, H + 600);
  ctx.save(); zoomAt(ctx, z, 540, 760);
  // leva polovina: Jaroslava
  ctx.fillStyle = '#EAFFB8'; ctx.fillRect(-100, -100, 640, 1300);
  ctx.fillStyle = '#E4E7F5'; ctx.fillRect(540, -100, 640, 1300);
  ctx.fillStyle = '#B7E04B'; ctx.fillRect(-100, 1120, 640, 900); ctx.fillStyle = '#BFC6E6'; ctx.fillRect(540, 1120, 640, 900);
  ctx.fillStyle = INK; ctx.fillRect(536, -100, 8, 1300 + 920);
  const fillL = kf(lt, [[2.0, 0], [3.6, 12, easeOut]]);
  calBoard(ctx, 270, 300, 450, 340, fillL, { cols: 4, rows: 3, title: 'JAROSLAVA', faces: true });
  calBoard(ctx, 810, 300, 450, 340, kf(lt, [[4.0, 0], [4.7, 1.2]]), { cols: 4, rows: 3, title: 'LJUBIVOJE', dust: true, ring: '#9aa3c7', faces: true });
  // figure
  const sw = Math.sin(t * 2.6);
  fig(C(JAR, { x: 270, y: 1150, s: 540, bob: BREATH(t), face: { eyes: 'happy', mouth: 'grin' }, arms: { L: [2.2, .3 + sw * .5], R: [.3, -.12] }, legs: STAND }));
  fig(C(LJU, { x: 810, y: 1150, s: 540, bob: BREATH(t * 1.3), face: { eyes: 'normal', look: [-.6, .3], mouth: 'frown', browUp: 1, browAng: .3 }, arms: { L: [.3, -.12], R: { ik: [.1, -.45], bend: -1 } }, legs: STAND, prop: phoneProp, headTilt: .06 }));
  sweatDrops(ctx, 880, 700, t, 1.0);
  confetti(ctx, 3.5, lt, 14, 7);
  ctx.restore();
  pill(ctx, 540, 243, 'ZA TRENERE I EDUKATORE', LIME, INK, 34, pt(lt, .1, .35), fadeIn(lt, .1, .1));
  const qk = pt(lt, 4.5, .35); if (lt > 4.5) { ctx.save(); ctx.translate(540, 520); ctx.scale(qk * 1.1, qk * 1.1); text(ctx, '?', 0, 0, 330, LIME, INK, 22, 'Poppins', 700); ctx.restore(); }
} });

// 1 - Šta je pun kalendar: cilj, 20 novih ljudi mesečno na tvojoj edukaciji (5.3 - 10.3)
SHOTS.push({ start: 5.3, end: 10.3, tr: 'whip', draw(ctx, lt, t) {
  ctxG = ctx; room(ctx, { wall: '#EAFFB8', floor: '#B7E04B', fy: 1130 });
  ctx.save(); zoomAt(ctx, 1 + lt * .015, 540, 700);
  const n = kf(lt, [[1.5, 0], [3.3, 20]]);
  calBoard(ctx, 540, 300, 860, 520, n, { cols: 5, rows: 4, title: 'TVOJA EDUKACIJA', faces: true });
  // brojač
  const bk = pt(lt, 1.4, .35); if (lt > 1.4) { ctx.save(); ctx.translate(900, 170); ctx.rotate(.08); ctx.scale(bk, bk);
    ctx.beginPath(); ctx.arc(0, 0, 92, 0, TAU); ctx.fillStyle = LIME; ctx.fill(); ctx.lineWidth = 9; ctx.strokeStyle = INK; ctx.stroke();
    text(ctx, String(Math.round(n)), 0, 6, 104, INK, null, 0, 'Poppins', 700); ctx.restore(); }
  const ck = pt(lt, .9, .35); if (lt > .9) { ctx.save(); ctx.translate(200, 190); ctx.rotate(-.08); ctx.scale(ck, ck); pill(ctx, 0, 0, 'CILJ', BLUE, '#fff', 54, 1); ctx.restore(); }
  const mk = pt(lt, .05, .4); drawCal(ctx, { x: 860, y: 1150, s: 330 * mk, rot: -.1, fill: 12, look: [-.5, -.3], mouth: 'grin', armL: 2.4, armR: 2.4, hop: Math.abs(Math.sin(t * 4)) * 14 * (lt > 1.4 ? 1 : 0) });
  const gk = pt(lt, 3.5, .3); if (lt > 3.5) pill(ctx, 270, 930, 'MESEČNO', BLUE, '#fff', 44, gk, fadeIn(lt, 3.5, .1));
  const nk = pt(lt, 4.0, .3); if (lt > 4.0) pill(ctx, 330, 1040, 'CILJ, NE GARANCIJA', '#fff', INK, 34, nk, fadeIn(lt, 4.0, .1));
  ctx.restore();
} });

// 2 - Ljubivoje u 23h (5.75 - 10.45)
SHOTS.push({ start: 10.3, end: 14.95, tr: 'whip', draw(ctx, lt, t) {
  ctxG = ctx; room(ctx, { wall: '#1b2150', wall2: NAVY, floor: '#141a40', fy: 1130 });
  ctx.save(); zoomAt(ctx, 1 + lt * .018 + (lt > 2.7 ? (lt - 2.7) * .03 : 0), 560, 720);
  // prozor + mesec + zvezde
  ctx.beginPath(); ctx.roundRect(50, 380, 250, 340, 18); ctx.fillStyle = '#0d1235'; ctx.fill(); ctx.lineWidth = 10; ctx.strokeStyle = '#cfd6ff'; ctx.stroke();
  ctx.beginPath(); ctx.arc(160, 480, 56, 0, TAU); ctx.fillStyle = '#fdf6c3'; ctx.fill(); ctx.beginPath(); ctx.arc(182, 462, 50, 0, TAU); ctx.fillStyle = '#0d1235'; ctx.fill();
  [[100, 430], [260, 640], [110, 650], [270, 420]].forEach(([sx, sy], i) => { ctx.globalAlpha = .55 + .45 * Math.sin(t * 3 + i); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(sx, sy, 5, 0, TAU); ctx.fill(); ctx.globalAlpha = 1; });
  ctx.beginPath(); ctx.moveTo(175, 380); ctx.lineTo(175, 720); ctx.moveTo(50, 550); ctx.lineTo(300, 550); ctx.lineWidth = 8; ctx.strokeStyle = '#cfd6ff'; ctx.stroke();
  // sat
  const min = lt < 1.0 ? '22:59' : '23:00'; const clk = pt(lt, .1, .3);
  ctx.save(); ctx.translate(850, 440); ctx.scale(clk, clk); ctx.beginPath(); ctx.roundRect(-160, -70, 320, 140, 26); ctx.fillStyle = '#05081d'; ctx.fill(); ctx.lineWidth = 8; ctx.strokeStyle = '#cfd6ff'; ctx.stroke();
  text(ctx, min, 0, 4, 100, lt < 1.0 ? '#7e8bd8' : LIME, null, 0, 'Poppins', 700); ctx.restore();
  // svetlo stone lampe
  const g = ctx.createRadialGradient(540, 850, 20, 540, 850, 600); g.addColorStop(0, 'rgba(255,230,150,.18)'); g.addColorStop(1, 'rgba(255,230,150,0)'); ctx.fillStyle = g; ctx.fillRect(0, 250, W, 1000);
  // Ljubivoje
  const typing = Math.sin(t * 17) * .05;
  fig(C(LJU, { x: 540, y: 1160, s: 760, bob: BREATH(t) + .004, face: { eyes: lt > 1.2 ? 'half' : 'normal', mouth: 'flat', browUp: 0, browAng: -.2 }, headTilt: .05, arms: { L: HANG.L, R: { ik: [.1 + typing, -.42], bend: -1 } }, legs: STAND, prop: phoneProp }));
  sweatDrops(ctx, 660, 600, t, 1.2);
  // poruka
  const bk = pt(lt, 3.15, .3); if (lt > 3.15) bubble(ctx, 800, 830, 'Cena je u opisu', { size: 42, fill: BLUE, col: '#fff', s: bk, tail: -160 });
  // zzz
  ctx.restore();
} });

// 3 - ljudi pitaju, pa nestanu (10.45 - 12.5)
SHOTS.push({ start: 14.95, end: 17.1, tr: 'whip', draw(ctx, lt, t) {
  ctxG = ctx; room(ctx, { wall: '#1b2150', wall2: NAVY, floor: '#141a40', fy: 1130 });
  ctx.save(); zoomAt(ctx, 1 + lt * .02, 540, 700);
  const lj = lt < 1.35 ? 'happy' : 'normal';
  fig(C(LJU, { x: 330, y: 1160, s: 700, bob: BREATH(t), face: { eyes: lt > 1.3 ? 'normal' : 'wide', mouth: lt > 1.3 ? 'frown' : 'o' }, arms: { L: HANG.L, R: { ik: [.1, -.42], bend: -1 } }, legs: STAND, prop: phoneProp, headTilt: lt > 1.3 ? .1 : 0 }));
  const items = [['Cena?', .15, 340, '#e8590c'], ['Slobodno?', .35, 580, '#d6336c'], ['Ima mesta?', .55, 820, '#2f9e6b']];
  items.forEach(([s, t0, y, col], i) => { const k = pt(lt, t0, .3), gone = inv(1.3 + i * .12, 1.7 + i * .12, lt);
    const x = 790 + gone * 50;
    if (lt < t0) return; ctx.save(); ctx.globalAlpha = 1 - gone; avatar(ctx, 600, y, 46 * k, col, 1, gone > 0 ? 1 : 0); bubble(ctx, x, y, s, { size: 44, s: k, noTail: true }); ctx.restore();
  });
  ctx.restore();
} });

// 4 - "Nije problem u tebi" (12.5 - 14.0)
SHOTS.push({ start: 17.1, end: 18.5, tr: 'whip', draw(ctx, lt, t) {
  ctxG = ctx; room(ctx, { wall: '#EEF1FF', floor: '#C9D2FF', fy: 1130 });
  ctx.save(); zoomAt(ctx, 1.02 + lt * .04, 540, 760);
  fig(C(LJU, { x: 450, y: 1160, s: 760, bob: BREATH(t), face: { eyes: lt > .85 ? 'happy' : 'normal', look: [.3, -.5], mouth: lt > .85 ? 'smile' : 'frown', browUp: 1, browAng: .25 }, arms: { L: [.35, -.15], R: [.35, -.15] }, legs: STAND, headTilt: .05 }));
  // misao + precrtavanje
  const k = pt(lt, .05, .35);
  ctx.save(); ctx.translate(540, 335); ctx.scale(k, k);
  ctx.beginPath(); ctx.ellipse(0, 0, 400, 100, 0, 0, TAU); ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = 7; ctx.strokeStyle = INK; ctx.stroke();
  text(ctx, 'Nisam dovoljno dobar?', 0, 4, 52, INK, null, 0, 'Poppins', 700);
  const sk = easeOut(inv(.72, .95, lt)); ctx.beginPath(); ctx.moveTo(-360, 0); ctx.lineTo(-360 + 720 * sk, -0 - 40 * sk + 20); ctx.lineWidth = 16; ctx.strokeStyle = RED; ctx.lineCap = 'round'; ctx.stroke();
  ctx.restore();
  // maskota u ćošku klima glavom
  const mk = pt(lt, .9, .35);
  if (lt > .9) drawCal(ctx, { x: 880, y: 1150, s: 360 * mk, rot: -.1, fill: 11, look: [-.6, 0], mouth: 'grin', armL: 2.0, armR: 2.6 + Math.sin(t * 10) * .2, hop: Math.abs(Math.sin(t * 6)) * 12 });
  ctx.restore();
} });

// 5 - "Problem je što te svaki klijent mora da juri" (14.0 - 16.95)
SHOTS.push({ start: 18.5, end: 21.4, tr: 'whip', draw(ctx, lt, t) {
  ctxG = ctx; room(ctx, { wall: '#EAF9FF', floor: '#C9D2FF', fy: 1130 });
  // pokretna pozadina
  const sc = lt * 520; ctx.fillStyle = '#d5deff';
  for (let i = -2; i < 8; i++) { const x = ((i * 320 - sc * .4) % 2560 + 2560) % 2560 - 400; ctx.beginPath(); ctx.roundRect(x, 330 + (i % 3) * 60, 220, 420 + (i % 2) * 80, 16); ctx.fill(); }
  ctx.fillStyle = '#fff'; for (let i = 0; i < 12; i++) { const x = ((i * 240 - sc) % 2880 + 2880) % 2880 - 400; ctx.fillRect(x, 1230, 120, 14); }
  ctx.save(); zoomAt(ctx, 1.02, 540, 760);
  const sp = 11;
  fig(C(LJU, { x: 270, y: 1150, s: 700, bob: Math.abs(Math.sin(t * sp / 2)) * -.02, lean: .12, face: { eyes: 'wide', mouth: 'o', look: [.8, 0] }, arms: { L: [.3 - Math.sin(t * sp) * .6, -.3], R: { ik: [.18, -.42], bend: -1 } }, legs: walkLegs(t, sp, .6), prop: phoneProp }));
  sweatDrops(ctx, 330, 560, t, 1);
  CLIENTS.slice(0, 3).forEach((cl, i) => { const gap = 300 + i * 190 + lt * (50 + i * 20); const x = 270 + gap, y = 1148, bobc = Math.abs(Math.sin(t * sp / 2 + i)) * -.02;
    fig(C(cl, { x, y, s: 520 - i * 30, bob: bobc, lean: .08, face: { eyes: 'normal', look: [.5, 0], mouth: 'flat' }, arms: walkArms(t + i, sp, .55), legs: walkLegs(t + i, sp, .6), flip: 1 }));
    for (let d = 0; d < 3; d++) { ctx.beginPath(); ctx.moveTo(x - 150 - d * 40, 920 - d * 40); ctx.lineTo(x - 210 - d * 40 - (lt * 40 % 30), 920 - d * 40); ctx.lineWidth = 6; ctx.strokeStyle = 'rgba(34,28,34,.35)'; ctx.stroke(); } });
  ctx.restore();
} });

// 6 - Jaroslava namešta sistem (16.95 - 19.0)
SHOTS.push({ start: 21.4, end: 23.4, tr: 'whip', draw(ctx, lt, t) {
  ctxG = ctx; room(ctx, { wall: '#EAFFB8', floor: '#B7E04B', fy: 1130 });
  ctx.save(); zoomAt(ctx, 1 + lt * .03, 540, 780);
  // lanac: osoba -> prijava -> kalendar
  const nodes = [[180, 340, 'osoba'], [540, 340, 'prijava'], [900, 340, 'kal']];
  nodes.forEach(([nx, ny, kind], i) => { const k = pt(lt, .45 + i * .35, .32); if (lt < .45 + i * .35) return;
    ctx.save(); ctx.translate(nx, ny); ctx.scale(k, k); ctx.beginPath(); ctx.roundRect(-110, -110, 220, 220, 36); ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = 8; ctx.strokeStyle = INK; ctx.stroke();
    if (kind === 'osoba') { avatar(ctx, 0, 0, 56, '#e8590c'); }
    else if (kind === 'prijava') { for (let r = 0; r < 3; r++) { ctx.beginPath(); ctx.roundRect(-62, -66 + r * 46, 124, 28, 8); ctx.fillStyle = PALE; ctx.fill(); ctx.lineWidth = 4; ctx.stroke(); } ctx.beginPath(); ctx.roundRect(-62, 64, 124, 24, 8); ctx.fillStyle = LIME; ctx.fill(); ctx.stroke(); }
    else { ctx.translate(-0, -6); ctx.scale(.28, .28); ctx.translate(0, 20); ctx.beginPath(); ctx.roundRect(-190, -210, 380, 420, 38); ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = 16; ctx.stroke(); ctx.fillStyle = BLUE; ctx.save(); ctx.clip(); ctx.fillRect(-200, -220, 400, 120); ctx.restore(); ctx.beginPath(); ctx.roundRect(-190, -210, 380, 420, 38); ctx.stroke(); for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) { ctx.beginPath(); ctx.roundRect(-160 + c * 80, -70 + r * 70, 66, 56, 12); ctx.fillStyle = (r * 4 + c) < 8 ? LIME : PALE; ctx.fill(); ctx.stroke(); } }
    ctx.restore(); if (i < 2) { const ak = easeOut(inv(.7 + i * .35, 1.0 + i * .35, lt)); ctx.beginPath(); ctx.moveTo(nx + 125, ny); ctx.lineTo(nx + 125 + 110 * ak, ny); ctx.lineWidth = 10; ctx.strokeStyle = INK; ctx.lineCap = 'round'; ctx.stroke();
      if (ak > .9) { ctx.beginPath(); ctx.moveTo(nx + 215, ny - 22); ctx.lineTo(nx + 245, ny); ctx.lineTo(nx + 215, ny + 22); ctx.stroke(); } } });
  // Jaroslava pritiska prekidač
  const sw = kf(lt, [[.1, 0], [.5, 1]]);
  fig(C(JAR, { x: 420, y: 1160, s: 700, bob: BREATH(t), face: { eyes: 'happy', mouth: 'grin' }, arms: { L: [.4, -.1], R: { ik: [.2 + .08 * (1 - sw), -.62], bend: -1 } }, legs: STAND, headTilt: -.04 }));
  const mk = pt(lt, .6, .35); if (lt > .6) drawCal(ctx, { x: 830, y: 1150, s: 480 * mk, rot: -.1, fill: kf(lt, [[.9, 4], [1.9, 11]]), look: [-.7, 0], mouth: 'grin', armL: 2.7 + Math.sin(t * 9) * .2, armR: 1.4, hop: Math.abs(Math.sin(t * 5)) * 14 });
  ctx.restore();
} });

// 7 - ljudi popune prijavu, kalendar se puni (19.0 - 22.85)
SHOTS.push({ start: 23.4, end: 27.3, tr: 'whip', draw(ctx, lt, t) {
  ctxG = ctx; room(ctx, { wall: '#EEF1FF', floor: '#C9D2FF', fy: 1130 });
  ctx.save(); zoomAt(ctx, 1 + lt * .02, 540, 760);
  const filled = kf(lt, [[.7, 0], [3.4, 20, ease]]);
  calBoard(ctx, 470, 270, 780, 470, filled, { cols: 5, rows: 4, title: 'NOVI LJUDI', faces: true });
  // tri klijenta idu ka tabli, prijave lete
  CLIENTS.slice(0, 3).forEach((cl, i) => { const x = 140 + i * 190, t0 = .15 + i * .22;
    const hold = kf(lt, [[t0, 0], [t0 + .4, 1]]), fly = inv(t0 + 1.0, t0 + 1.55, lt);
    fig(C(cl, { x, y: 1170, s: 440, bob: BREATH(t + i), face: { eyes: 'happy', mouth: 'smile' }, arms: { L: HANG.L, R: lt > t0 + 1.0 ? [.9, -.3] : { ik: [.12, -.5], bend: -1 } }, legs: STAND }));
    if (fly < 1) { const sx = x + 40, sy = 900, ex = 300 + i * 150, ey = 520; const p = easeOut(fly), cx = lerp(sx, ex, p), cy = lerp(sy, ey, p) - Math.sin(p * Math.PI) * 220;
      if (lt > t0 + .3) { ctx.save(); ctx.translate(cx, cy); ctx.rotate(-.2 + p * .5); ctx.scale(1 - p * .45, 1 - p * .45); ctx.beginPath(); ctx.roundRect(-50, -64, 100, 128, 12); ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = 6; ctx.strokeStyle = INK; ctx.stroke();
        for (let r = 0; r < 3; r++) { ctx.beginPath(); ctx.moveTo(-30, -34 + r * 26); ctx.lineTo(30, -34 + r * 26); ctx.lineWidth = 6; ctx.stroke(); } ctx.restore(); } } });
  fig(C(JAR, { x: 910, y: 1160, s: 600, bob: BREATH(t), face: { eyes: 'happy', mouth: 'grin' }, arms: { L: [2.2, .3 + Math.sin(t * 7) * .5], R: [.3, -.12] }, legs: STAND }));
  spark(ctx, 1010, 640, 40, t, t); spark(ctx, 780, 940, 26, t + 1, t * 1.3);
  ctx.restore();
} });

// 8 - Nameštanje je besplatno (22.85 - 24.35)
SHOTS.push({ start: 27.3, end: 28.8, tr: 'whip', draw(ctx, lt, t) {
  ctxG = ctx; ctx.fillStyle = LIME; ctx.fillRect(-100, -300, W + 200, H + 600);
  ctx.save(); ctx.translate(540, 640); for (let i = 0; i < 14; i++) { ctx.rotate(TAU / 14); ctx.fillStyle = i % 2 ? 'rgba(255,255,255,.28)' : 'rgba(255,255,255,0)'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-120, -1400); ctx.lineTo(120, -1400); ctx.fill(); } ctx.restore();
  const k = pt(lt, .08, .45);
  ctx.save(); ctx.translate(540, 690); ctx.rotate(-.06); ctx.scale(k, k);
  ctx.beginPath(); for (let i = 0; i < 32; i++) { const a = i * Math.PI / 16 - Math.PI / 2, r = i % 2 ? 350 : 405; ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r); } ctx.closePath(); ctx.fillStyle = BLUE; ctx.fill(); ctx.lineWidth = 14; ctx.lineJoin = 'round'; ctx.strokeStyle = INK; ctx.stroke();
  text(ctx, '0 €', 0, -20, 280, '#fff', INK, 18, 'Poppins', 700);
  pill(ctx, 0, 190, 'BESPLATNO', LIME, INK, 52, 1); ctx.restore();
  const mk = pt(lt, .4, .35); if (lt > .4) drawCal(ctx, { x: 170, y: 1160, s: 400 * mk, rot: .08, fill: 12, look: [.6, 0], mouth: 'grin', armL: 2.7, armR: 1.4, hop: Math.abs(Math.sin(t * 7)) * 16 });
  confetti(ctx, .1, lt, 24, 11);
} });

// 9 - Plaćaš tek kad vidiš rezultat (24.35 - 26.6)
SHOTS.push({ start: 28.8, end: 31.0, tr: 'whip', draw(ctx, lt, t) {
  ctxG = ctx; room(ctx, { wall: '#EEF1FF', floor: '#C9D2FF', fy: 1130 });
  ctx.save(); zoomAt(ctx, 1 + lt * .02, 540, 760);
  const open = inv(1.35, 1.65, lt);
  calBoard(ctx, 250, 300, 420, 400, kf(lt, [[.1, 0], [1.3, 16, easeOut]]), { cols: 5, rows: 4, faces: true });
  if (lt > 1.35) { const ck = pt(lt, 1.35, .4); ctx.save(); ctx.translate(250, 340); ctx.scale(ck, ck); ctx.beginPath(); ctx.arc(0, 0, 58, 0, TAU); ctx.fillStyle = LIME; ctx.fill(); ctx.lineWidth = 8; ctx.strokeStyle = INK; ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-34, 4); ctx.lineTo(-8, 30); ctx.lineTo(38, -26); ctx.lineWidth = 16; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke(); ctx.restore(); }
  // tegla sa novčićima i katanac
  ctx.save(); ctx.translate(830, 760); ctx.beginPath(); ctx.roundRect(-120, -70, 240, 330, 36); ctx.fillStyle = 'rgba(255,255,255,.85)'; ctx.fill(); ctx.lineWidth = 8; ctx.strokeStyle = INK; ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-136, -110, 272, 58, 16); ctx.fillStyle = '#e9ecff'; ctx.fill(); ctx.stroke();
  const coins = Math.floor(inv(1.75, 2.15, lt) * 3); for (let c = 0; c < coins; c++) { ctx.beginPath(); ctx.ellipse(-50 + (c % 2) * 100, 215 - c * 40, 46, 20, 0, 0, TAU); ctx.fillStyle = '#ffd23a'; ctx.fill(); ctx.lineWidth = 5; ctx.stroke(); }
  text(ctx, '€', 0, 100, 120, INK, null, 0, 'Poppins', 700);
  // katanac
  const lockY = -150 - open * 90, la = 1 - open * 1; ctx.globalAlpha = la; ctx.translate(0, lockY); ctx.beginPath(); ctx.arc(0, -34, 38, Math.PI, 0); ctx.lineWidth = 16; ctx.strokeStyle = INK; ctx.stroke(); ctx.beginPath(); ctx.roundRect(-56, -34, 112, 86, 16); ctx.fillStyle = '#ffd23a'; ctx.fill(); ctx.lineWidth = 7; ctx.stroke(); ctx.globalAlpha = 1; ctx.restore();
  // Jaroslava gleda tablu, zatim uplata
  const coinArm = lt > 1.6 ? { ik: [.18, -.7], bend: -1 } : { ik: [.2, -.5], bend: -1 };
  fig(C(JAR, { x: 570, y: 1160, s: 580, bob: BREATH(t), face: { eyes: 'happy', look: [-.6, 0], mouth: 'smile' }, arms: { L: [.4, -.1], R: coinArm }, legs: STAND, headTilt: -.04 }));
  ctx.restore();
} });

// 10 - tri edukatora mesečno (26.6 - 28.95)
SHOTS.push({ start: 31.0, end: 33.3, tr: 'whip', draw(ctx, lt, t) {
  ctxG = ctx; room(ctx, { wall: '#EAFFB8', floor: '#B7E04B', fy: 1130 });
  ctx.save(); zoomAt(ctx, 1 + lt * .018, 540, 760);
  const ed = [C(JAR, {}), C(CLIENTS[2], { outfit: 'hoodie', cols: [BLUE, BLUE] }), C(CLIENTS[3], { outfit: 'tee', cols: [BLUE, BLUE], glasses: 'round', hair: 'bun' })];
  const xs = [200, 540, 880];
  ed.forEach((e, i) => { const t0 = .55 + i * .3, k = pt(lt, t0, .3);
    fig(C(e, { x: xs[i], y: 1160, s: 560, bob: BREATH(t + i * 2), face: { eyes: 'happy', mouth: 'smile' }, arms: { L: lt > t0 ? [2.2, .3 + Math.sin(t * 7 + i) * .5] : HANG.L, R: HANG.R }, legs: STAND }));
    if (lt > t0) { ctx.save(); ctx.translate(xs[i], 450); ctx.scale(k, k); ctx.beginPath(); ctx.arc(0, 0, 82, 0, TAU); ctx.fillStyle = BLUE; ctx.fill(); ctx.lineWidth = 8; ctx.strokeStyle = INK; ctx.stroke(); text(ctx, String(i + 1), 0, 6, 110, '#fff', null, 0, 'Poppins', 700); ctx.restore(); } });
  const hk = pt(lt, .15, .35); ctx.save(); ctx.translate(540, 250); ctx.scale(hk, hk); pill(ctx, 0, 0, 'MESEČNO', '#fff', INK, 50, 1); ctx.restore();
  ctx.restore();
} });

// 11 - Napiši INFO u komentaru (28.95 - 33.0)
SHOTS.push({ start: 33.3, end: 37.3, tr: 'cut', draw(ctx, lt, t) {
  ctxG = ctx; ctx.fillStyle = BLUE; ctx.fillRect(-100, -300, W + 200, H + 600);
  ctx.save(); ctx.translate(540, 640); for (let i = 0; i < 18; i++) { ctx.rotate(TAU / 18); ctx.fillStyle = i % 2 ? 'rgba(255,255,255,.07)' : 'rgba(255,255,255,0)'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-90, -1500); ctx.lineTo(90, -1500); ctx.fill(); } ctx.restore();
  ctx.fillStyle = '#1f38c9'; ctx.fillRect(0, 1130, W, 900);
  const mk = pt(lt, .05, .4);
  drawCal(ctx, { x: 540, y: 1100, s: 600 * mk, rot: -.1 + Math.sin(t * 3) * .02, fill: 12, look: [0, .6], mouth: 'grin', armL: 2.5 + Math.sin(t * 6) * .2, armR: 2.5 - Math.sin(t * 6) * .2, hop: Math.abs(Math.sin(lt * 4)) * 14 });
  // komentar-polje
  const bk = pt(lt, .3, .35); ctx.save(); ctx.translate(540, 1415); ctx.scale(bk, bk);
  ctx.beginPath(); ctx.roundRect(-400, -60, 800, 120, 60); ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = 7; ctx.strokeStyle = INK; ctx.stroke();
  const typed = lt > .5 ? 'INFO'.slice(0, Math.floor((lt - .5) / .1)) : '';
  if (typed.length < 4 || lt < 1.2) { text(ctx, typed || 'Napiši komentar...', typed ? -340 + (typed.length * 0) : 0, 4, 46, typed ? INK : '#9aa3c7', null, 0, 'Poppins', 700, typed ? 'left' : 'center'); }
  else text(ctx, 'INFO', -340, 4, 46, INK, null, 0, 'Poppins', 700, 'left');
  if (Math.floor(t * 2.5) % 2 === 0 && lt < 1.2) { ctx.fillStyle = INK; ctx.fillRect(-340 + (typed.length * 28) + 2, -22, 4, 44); }
  circle(ctx, 330, 0, 40); ctx.fillStyle = LIME; ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(318, 14); ctx.lineTo(318, -14); ctx.lineTo(346, 0); ctx.closePath(); ctx.fillStyle = INK; ctx.fill(); ctx.restore();
  // veliki INFO
  const ik = pt(lt, 1.0, .45); if (lt > 1.0) { ctx.save(); ctx.translate(540, 300); ctx.rotate(-.04); const pul = 1 + Math.sin(t * 6) * .03; ctx.scale(ik * pul, ik * pul);
    ctx.beginPath(); ctx.roundRect(-290, -130, 580, 260, 70); ctx.fillStyle = LIME; ctx.fill(); ctx.lineWidth = 10; ctx.strokeStyle = INK; ctx.stroke(); text(ctx, 'INFO', 0, 8, 190, INK, null, 0, 'Poppins', 700); ctx.restore(); }
  pill(ctx, 540, 462, 'Bez garancije rezultata', '#fff', INK, 30, pt(lt, 1.3, .3), fadeIn(lt, 1.3, .1));
  confetti(ctx, 1.0, lt, 22, 21);
} });
