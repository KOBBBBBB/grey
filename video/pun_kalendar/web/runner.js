// Bočni trkač: pravi ciklus trčanja (dvokoščani udovi preko IK-a, stopalo kontaktira tlo, ruke naizmenično u laktu, nagib i poskakivanje).
// o: x, y (tlo ispod stopala), s (visina), t (sekunde), cad (koraci u sekundi), cols, hair, hairCol, skin, phone, face, lean, speed (0..1 = jačina trčanja)
function ik2(sx, sy, tx, ty, l1, l2, bend) {          // bend: +1 koleno/lakat napred (desno), -1 nazad
  let dx = tx - sx, dy = ty - sy; let d = Math.hypot(dx, dy); const md = (l1 + l2) * .998; if (d > md) { dx *= md / d; dy *= md / d; d = md; }
  d = Math.max(d, Math.abs(l1 - l2) + 1e-4);
  const a = Math.atan2(dy, dx), c = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  const ang = a - bend * c; const ex = sx + Math.cos(ang) * l1, ey = sy + Math.sin(ang) * l1;
  return [[sx, sy], [ex, ey], [sx + dx, sy + dy]];
}
function runnerPose(ph, o) {
  // ph 0..1 jedne noge. Zamah napred u vazduhu, oslonac vuče stopalo unazad po tlu.
  const stride = .17 * (o.speed == null ? 1 : o.speed), lift = .11 * (o.speed == null ? 1 : o.speed), st = .42;
  const p = ph - Math.floor(ph);
  if (p < st) { const u = p / st; return [stride - 2 * stride * u, 0]; }                   // oslonac: napred -> nazad, na tlu
  const u = (p - st) / (1 - st); const e = u * u * (3 - 2 * u);
  return [-stride + 2 * stride * e, -lift * Math.sin(Math.PI * u) ** .8];                      // zamah: nazad -> napred, podignuto
}
function runner(ctx, o) {
  const s = o.s || 500, t = o.t || 0, cad = o.cad || 2.6, sp = o.speed == null ? 1 : o.speed;
  const ph = t * cad + (o.off || 0), cols = o.cols || [BLUE, BLUE], hcol = o.hairCol || '#3a2418';
  const lean = (o.lean == null ? .16 : o.lean) * sp, lw = .028, ink = INK;
  const bob = -Math.abs(Math.sin(Math.PI * ph)) * .028 * sp;                              // telo se podiže u fazi letenja
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(40,20,30,.22)'; ctx.beginPath(); ctx.ellipse(0, 0, .22, .035, 0, 0, TAU); ctx.fill();
  const hipY = -.285 + bob * .6, hipX = 0;
  // ugaono pomeranje torza oko kuka
  const rot = (x, y) => { const dx = x - hipX, dy = y - hipY, c = Math.cos(lean), sn = Math.sin(lean); return [hipX + dx * c - dy * sn, hipY + dx * sn + dy * c]; };
  const sh = rot(0, -.535 + bob * .6 + .0), hd = rot(.02, -.77 + bob * .6);
  const limb = (pts, w) => { ctx.beginPath(); ctx.moveTo(...pts[0]); ctx.lineTo(...pts[1]); ctx.lineTo(...pts[2]); ctx.lineWidth = w; ctx.strokeStyle = ink; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke(); };
  const leg = (ph2) => { const [fx, fy] = runnerPose(ph2, o); const pts = ik2(hipX, hipY, hipX + fx, -.012 + fy, .155, .155, 1);
    limb(pts, lw); ctx.beginPath(); ctx.ellipse(pts[2][0] + .03, pts[2][1] + .004, .05, .022, 0, 0, TAU); ctx.fillStyle = ink; ctx.fill(); };
  const arm = (ph2, near) => {   // zamah ruke suprotan nozi, lakat savijen
    const sw = Math.sin(2 * Math.PI * ph2) * .85 * sp, a1 = (o.holdArm && near) ? .55 : sw, flex = (o.holdArm && near) ? 1.5 : 1.25 + .35 * Math.cos(2 * Math.PI * ph2) * sp;
    const L1 = .14, L2 = .13, ex = sh[0] + Math.sin(a1) * L1, ey = sh[1] + Math.cos(a1) * L1; const a2 = a1 + flex; const hx = ex + Math.sin(a2) * L2, hy = ey + Math.cos(a2) * L2;
    limb([sh, [ex, ey], [hx, hy]], lw); ctx.beginPath(); ctx.arc(hx, hy, .03, 0, TAU); ctx.fillStyle = ink; ctx.fill();
    if (o.phone && near) { ctx.save(); ctx.translate(hx + .01, hy - .02); ctx.rotate(a2 - 1.2); ctx.beginPath(); ctx.roundRect(-.03, -.065, .06, .1, .01); ctx.fillStyle = '#222'; ctx.fill(); ctx.beginPath(); ctx.roundRect(-.024, -.057, .048, .08, .007); ctx.fillStyle = '#7fd0ff'; ctx.fill(); ctx.restore(); }
  };
  // daleki udovi
  arm(ph + .5, false); leg(ph + .5);
  // torzo
  ctx.save(); ctx.translate(hipX, hipY); ctx.rotate(lean); ctx.translate(-hipX, -hipY);
  const tw = .2, top = -.62 + bob * .6, bot = -.27 + bob * .3;
  ctx.beginPath(); ctx.roundRect(-tw / 2, top, tw, bot - top, [.09, .09, .11, .11]); ctx.fillStyle = cols[0]; ctx.fill(); ctx.lineWidth = .017; ctx.strokeStyle = ink; ctx.stroke();
  ctx.restore();
  leg(ph); arm(ph, true);
  // glava (profil, okrenuta nadesno)
  const hr = .19; ctx.save(); ctx.translate(hd[0], hd[1]); ctx.rotate(lean * .5 + Math.sin(ph * TAU) * .015);
  const hairBack = () => {
    if (o.hair === 'ponytail') { const sw2 = Math.sin(ph * TAU * 1 - .6) * .35; ctx.save(); ctx.translate(-.14, -.04); ctx.rotate(-1.9 + sw2); ctx.beginPath(); ctx.ellipse(0, .1, .06, .15, 0, 0, TAU); ctx.fillStyle = hcol; ctx.fill(); ctx.lineWidth = .014; ctx.strokeStyle = ink; ctx.stroke(); ctx.restore(); }
  };
  hairBack();
  ctx.beginPath(); ctx.arc(0, 0, hr, 0, TAU); ctx.fillStyle = o.skin || HEAD; ctx.fill(); ctx.lineWidth = .017; ctx.strokeStyle = ink; ctx.stroke();
  // kosa
  ctx.fillStyle = hcol; ctx.strokeStyle = ink; ctx.lineWidth = .014;
  if (o.hair === 'curls') { const R = rng(9); for (let i = 0; i < 11; i++) { const a = Math.PI * 1.02 + i * .26 + (i > 8 ? .1 : 0); ctx.beginPath(); ctx.arc(Math.cos(a) * hr * 1.0, Math.sin(a) * hr * 1.0, .062 + R() * .012, 0, TAU); ctx.fill(); ctx.stroke(); }
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, hr - .004, Math.PI * .88, Math.PI * 1.84); ctx.closePath(); ctx.fillStyle = hcol; ctx.fill(); }
  else { ctx.beginPath(); ctx.arc(0, 0, hr + .008, Math.PI * (o.hair === 'bob' ? .72 : .9), Math.PI * 1.88); ctx.lineTo(.08, -.1); ctx.closePath(); ctx.fill(); ctx.stroke();
    if (o.hair === 'bob') { ctx.beginPath(); ctx.roundRect(-.2, -.06, .13, .2, .05); ctx.fill(); ctx.stroke(); } }
  // lice u profilu
  const f = o.face || {}; const ex = .09, ey = .0;
  ctx.beginPath(); ctx.ellipse(ex, ey, .042, f.eyes === 'wide' ? .05 : .042, 0, 0, TAU); ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = .012; ctx.strokeStyle = ink; ctx.stroke();
  ctx.beginPath(); ctx.arc(ex + .018, ey, .018, 0, TAU); ctx.fillStyle = ink; ctx.fill();
  ctx.beginPath(); ctx.moveTo(ex - .03, ey - .065); ctx.quadraticCurveTo(ex, ey - .085 - (f.brow || 0) * .02, ex + .04, ey - .06); ctx.lineWidth = .013; ctx.stroke();
  if (f.mouth === 'o') { ctx.beginPath(); ctx.ellipse(.15, .07, .02, .028, 0, 0, TAU); ctx.fillStyle = '#5a1e24'; ctx.fill(); ctx.lineWidth = .01; ctx.stroke(); }
  else { ctx.beginPath(); ctx.arc(.1, .045, .045, .4, 1.5); ctx.lineWidth = .013; ctx.stroke(); }
  ctx.restore();
  ctx.restore();
}
