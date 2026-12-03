/* Shared drawing library for "You Are Always Looking at the Past" (v2).
   Everything is a pure function of the state passed in (no clock, no unseeded random).
   No outlines: shapes are separated by colour; "flat" shapes carry radial/curved gradients,
   some layers (clouds, nebula steps, far ridges) are truly flat on purpose. */
(function () {
  const W = 1920, H = 1080;
  const TAU = Math.PI * 2;
  let NEB_DX = 0;

  function prng(a) {
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  function rgba(hex, a) {
    const n = parseInt(hex.slice(1), 16);
    return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
  }
  function setCam(ctx, cam) { const s = cam.s; ctx.setTransform(s, 0, 0, s, W / 2 - cam.x * s, H / 2 - cam.y * s); }
  function screen(ctx) { ctx.setTransform(1, 0, 0, 1, 0, 0); }
  function toScreen(cam, x, y) { return [W / 2 + (x - cam.x) * cam.s, H / 2 + (y - cam.y) * cam.s]; }

  // Soft halo: loses half its brightness about `half` screen px beyond the body edge.
  function halo(ctx, x, y, r, col, half, alpha, camS) {
    const h = half / (camS || 1), R = r + h * 4, k = r * 0.6;
    const g = ctx.createRadialGradient(x, y, k, x, y, R);
    const stop = (d) => clamp((d - k) / (R - k), 0, 1);
    g.addColorStop(0, rgba(col, alpha));
    g.addColorStop(stop(r), rgba(col, alpha * 0.9));
    g.addColorStop(stop(r + h * 0.5), rgba(col, alpha * 0.66));
    g.addColorStop(stop(r + h), rgba(col, alpha * 0.45));
    g.addColorStop(stop(r + h * 2), rgba(col, alpha * 0.16));
    g.addColorStop(1, rgba(col, 0));
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, R, 0, TAU); ctx.fill();
  }
  function ringHalo(ctx, x, y, r, col, alpha) {
    for (let i = 3; i >= 1; i--) flatDisc(ctx, x, y, r * (1 + i * 0.45), rgba(col, alpha * (0.5 - i * 0.12)));
  }
  function disc(ctx, x, y, r, inner, outer, ox, oy) {
    const g = ctx.createRadialGradient(x + (ox || 0) * r, y + (oy || 0) * r, r * 0.05, x, y, r);
    g.addColorStop(0, inner); g.addColorStop(1, outer);
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill();
  }
  function flatDisc(ctx, x, y, r, col) { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); }
  function capsule(ctx, x1, y1, x2, y2, w, fill) {
    ctx.strokeStyle = fill; ctx.lineWidth = w; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
  }

  // ---------- stars ----------
  const STAR_COLS = ["#cfe0ff", "#9fc4ff", "#b9a6ff", "#8ff0ea", "#ffffff", "#e0b8ff", "#ffe07a", "#ff9a8a"];
  function makeStars(seed, n, w, h, rmin, rmax) {
    const r = prng(seed), a = [];
    for (let i = 0; i < n; i++) {
      const p = Math.pow(r(), 3);
      a.push({ W: w, x: (r() - 0.5) * w, y: (r() - 0.5) * h, r: lerp(rmin, rmax, p), c: STAR_COLS[(r() * STAR_COLS.length) | 0], a: 0.5 + 0.5 * r() });
    }
    return a;
  }
  function sparkle(ctx, x, y, r, col, a) {
    ctx.fillStyle = rgba(col, a);
    ctx.beginPath();
    ctx.moveTo(x, y - r * 3); ctx.quadraticCurveTo(x, y, x + r * 3, y); ctx.quadraticCurveTo(x, y, x, y + r * 3);
    ctx.quadraticCurveTo(x, y, x - r * 3, y); ctx.quadraticCurveTo(x, y, x, y - r * 3); ctx.fill();
  }
  function drawStars(ctx, stars, alpha, camS, glowAbove) {
    ctx.save();
    for (const s0 of stars) {
      const xx = s0.x + NEB_DX * (0.15 + 0.22 * s0.r), Wd = s0.W || 3000; const s = { x: ((xx + Wd / 2) % Wd + Wd) % Wd - Wd / 2, y: s0.y, r: s0.r, c: s0.c, a: s0.a };
      const rr = s.r / Math.sqrt(camS);
      if (glowAbove && s.r > glowAbove) {
        if (!drawStars.noHalo) halo(ctx, s.x, s.y, rr, s.c, 14, 0.35 * alpha * s.a, camS);
        sparkle(ctx, s.x, s.y, rr, s.c, s.a * alpha);
      }
      ctx.fillStyle = rgba(s.c, s.a * alpha);
      ctx.beginPath(); ctx.arc(s.x, s.y, rr, 0, TAU); ctx.fill();
    }
    ctx.restore();
  }

  // ---------- flat stepped cloud / nebula shapes ----------
  // smooth closed blob through jittered ellipse points (one shape, no beads)
  function blobPath(ctx, x, y, w, h, seed, n) {
    const r = prng(seed); n = n || 12; const pts = [];
    for (let i = 0; i < n; i++) {
      const a = (i / n) * TAU, k = 0.78 + 0.34 * r();
      pts.push([x + Math.cos(a) * w / 2 * k, y + Math.sin(a) * h / 2 * (0.7 + 0.5 * r())]);
    }
    ctx.beginPath();
    const mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
    let m = mid(pts[n - 1], pts[0]); ctx.moveTo(m[0], m[1]);
    for (let i = 0; i < n; i++) { const p = pts[i], q = pts[(i + 1) % n], mm = mid(p, q); ctx.quadraticCurveTo(p[0], p[1], mm[0], mm[1]); }
    ctx.closePath();
  }
  function blobCloud(ctx, x, y, w, h, col, seed, flatBottom) {
    ctx.fillStyle = col; blobPath(ctx, x, y, w, h * 2, seed, 14); ctx.fill();
  }
  // stepped flat nebula: concentric flat layers, each a single smooth shape
  function softNebula(ctx, x, y, w, h, cols, seed, alpha) {
    x += NEB_DX * 0.5; ctx.save(); const baseA = ctx.globalAlpha;
    for (let i = 0; i < cols.length; i++) {
      const k = 1 - i * 0.22, cx = x + i * w * 0.03, cy = y - i * h * 0.04;
      ctx.globalAlpha = alpha * baseA * 0.8;
      ctx.save(); ctx.translate(cx, cy); ctx.scale(1, (h * 2 * k) / (w * k));
      const gg = ctx.createRadialGradient(0, 0, 0, 0, 0, w * k * 0.5);
      gg.addColorStop(0, cols[i]); gg.addColorStop(0.6, rgba(cols[i], 0.55)); gg.addColorStop(1, rgba(cols[i], 0));
      ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(0, 0, w * k * 0.5, 0, TAU); ctx.fill(); ctx.restore();
    }
    ctx.restore();
  }
  function nebula(ctx, x, y, w, h, cols, seed, alpha) {
    x += NEB_DX * 0.5;
    ctx.save(); const baseA = ctx.globalAlpha;
    for (let i = 0; i < cols.length; i++) {
      const k = 1 - i * 0.24;
      ctx.globalAlpha = alpha * (1 - i * 0.13) * baseA;
      const cx = x + i * w * 0.03, cy = y - i * h * 0.04;
      const gg = ctx.createRadialGradient(cx, cy, 0, cx, cy, w * k * 0.5);
      gg.addColorStop(0, cols[Math.min(i + 1, cols.length - 1)]); gg.addColorStop(1, cols[i]);
      ctx.fillStyle = i >= 2 ? gg : cols[i]; blobPath(ctx, cx, cy, w * k, h * 2 * k, seed + i * 7, 14); ctx.fill();
    }
    ctx.restore();
  }

  // ---------- text ----------
  function label(ctx, txt, x, y, size, alpha, opts) {
    if (alpha <= 0.001) return;
    opts = opts || {};
    ctx.save(); screen(ctx);
    ctx.globalAlpha = alpha;
    ctx.font = `${opts.weight || 700} ${size}px Poppins`;
    ctx.textAlign = opts.align || "center"; ctx.textBaseline = "middle";
    ctx.fillStyle = opts.color || "#f2f5ff";
    ctx.fillText(txt, x, y);
    ctx.restore();
  }

  const MOTES = (() => { const r = prng(321), a = []; for (let i = 0; i < 70; i++) a.push({ x: (r() - 0.5) * 2400, y: (r() - 0.5) * 1400, v: 20 + r() * 45, w: r() * 6.28, r: 2 + r() * 3.5, c: ["#7fe6e0", "#b9a6ff", "#9fd0ff", "#e88ad0"][(r() * 4) | 0] }); return a; })();
  // drawn in screen space so they drift past the camera like dust near the lens
  function motes(ctx, t, alpha, ox, oy) {
    if (alpha <= 0) return; screen(ctx);
    for (const m of MOTES) {
      let x = m.x + (ox || 0) + Math.sin(t * 0.6 + m.w) * 30, y = m.y - m.v * t + (oy || 0);
      x = ((x + 1200) % 2400 + 2400) % 2400 - 1200; y = ((y + 700) % 1400 + 1400) % 1400 - 700;
      ctx.fillStyle = rgba(m.c, 0.55 * alpha); ctx.beginPath(); ctx.arc(W / 2 + x, H / 2 + y, m.r, 0, TAU); ctx.fill();
    }
  }

  // ---------- the person: beanie, scarf, sitting hugging knees ----------
  function person(ctx, x, y, sc, look, night, blink) {
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
    const jacketA = night ? "#2aa0c0" : "#35b9c4", jacketB = night ? "#174a86" : "#1d5e93";
    const pants = night ? "#2c2c86" : "#33338f";
    const sh = ctx.createRadialGradient(10, 2, 4, 10, 2, 70);
    sh.addColorStop(0, "rgba(5,3,20,0.45)"); sh.addColorStop(1, "rgba(5,3,20,0)");
    ctx.fillStyle = sh; ctx.beginPath(); ctx.ellipse(10, 2, 70, 12, 0, 0, TAU); ctx.fill();
    capsule(ctx, -6, -14, 58, -62, 30, pants);
    capsule(ctx, 58, -62, 84, -6, 26, pants);
    ctx.fillStyle = "#1b1446"; ctx.beginPath(); ctx.ellipse(92, -6, 18, 9, 0, 0, TAU); ctx.fill();
    let g = ctx.createLinearGradient(-40, -130, 30, 0);
    g.addColorStop(0, jacketA); g.addColorStop(1, jacketB);
    ctx.fillStyle = g; ctx.beginPath();
    ctx.moveTo(-44, -6); ctx.quadraticCurveTo(-56, -70, -30, -118);
    ctx.quadraticCurveTo(-4, -140, 22, -118); ctx.quadraticCurveTo(34, -70, 24, -6); ctx.closePath(); ctx.fill();
    capsule(ctx, 4, -104, 50, -66, 22, jacketB);
    ctx.fillStyle = "#d98763"; ctx.beginPath(); ctx.arc(56, -64, 10, 0, TAU); ctx.fill();
    ctx.save(); ctx.translate(-6, -150); ctx.rotate(look || 0);
    ctx.fillStyle = "#e23a55"; ctx.beginPath(); ctx.ellipse(0, 30, 34, 13, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = "#d98763"; ctx.beginPath(); ctx.arc(0, 0, 34, 0, TAU); ctx.fill();
    ctx.fillStyle = "#eea47c"; ctx.beginPath(); ctx.arc(5, -3, 29, 0, TAU); ctx.fill();
    ctx.fillStyle = "#e48d68"; ctx.beginPath(); ctx.ellipse(33, 4, 7, 6, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = "#2a1640"; ctx.beginPath(); ctx.ellipse(19, -4, 3.6, 5 * (1 - 0.85 * (blink || 0)), 0, 0, TAU); ctx.fill();
    ctx.fillStyle = "rgba(240,90,120,0.35)"; ctx.beginPath(); ctx.arc(14, 12, 6, 0, TAU); ctx.fill();
    g = ctx.createLinearGradient(-30, -40, 20, -10);
    g.addColorStop(0, "#7a3fd6"); g.addColorStop(1, "#4b23a8");
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-37, -2); ctx.quadraticCurveTo(-36, -44, 2, -44); ctx.quadraticCurveTo(30, -42, 33, -12);
    ctx.lineTo(-37, -2); ctx.closePath(); ctx.fill();
    ctx.fillStyle = "#9b6af0"; ctx.beginPath(); ctx.ellipse(-2, -9, 37, 8, -0.15, 0, TAU); ctx.fill();
    ctx.fillStyle = "#c79bff"; ctx.beginPath(); ctx.arc(-8, -47, 9, 0, TAU); ctx.fill();
    ctx.restore();
    ctx.restore();
  }
  // conifer: two flat tones split down the middle (no outline)
  function tree(ctx, x, y, h, light, dark) {
    const w = h * 0.42;
    ctx.fillStyle = dark; ctx.beginPath(); ctx.moveTo(x, y - h); ctx.lineTo(x + w, y); ctx.lineTo(x, y); ctx.closePath(); ctx.fill();
    ctx.fillStyle = light; ctx.beginPath(); ctx.moveTo(x, y - h); ctx.lineTo(x - w, y); ctx.lineTo(x, y); ctx.closePath(); ctx.fill();
  }
  function rock(ctx, x, y, r, light, dark) {
    ctx.fillStyle = dark; ctx.beginPath(); ctx.ellipse(x, y, r, r * 0.6, 0, Math.PI, TAU); ctx.fill();
    ctx.fillStyle = light; ctx.beginPath(); ctx.ellipse(x - r * 0.25, y - r * 0.05, r * 0.6, r * 0.42, 0, Math.PI, TAU); ctx.fill();
  }
  function telescope(ctx, x, y, night) {
    const leg = night ? "#3b3a8e" : "#47358f";
    capsule(ctx, x, y - 70, x - 34, y, 7, leg); capsule(ctx, x, y - 70, x + 30, y, 7, leg); capsule(ctx, x, y - 70, x + 4, y, 7, leg);
    ctx.save(); ctx.translate(x, y - 78); ctx.rotate(-0.62);
    const g = ctx.createLinearGradient(-60, -16, 70, 16);
    g.addColorStop(0, "#b89cff"); g.addColorStop(1, "#6a4fd0");
    ctx.fillStyle = g; ctx.beginPath(); ctx.roundRect(-55, -15, 120, 30, 12); ctx.fill();
    ctx.fillStyle = "#2fd0c0"; ctx.beginPath(); ctx.roundRect(52, -18, 18, 36, 6); ctx.fill();
    ctx.restore();
  }
  function hillPath(ctx, pts, bottom) {
    ctx.beginPath(); ctx.moveTo(pts[0][0], bottom); ctx.lineTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) {
      const p0 = pts[i - 1], p1 = pts[i], mx = (p0[0] + p1[0]) / 2;
      ctx.bezierCurveTo(mx, p0[1], mx, p1[1], p1[0], p1[1]);
    }
    ctx.lineTo(pts[pts.length - 1][0], bottom); ctx.closePath();
  }

  const DUSK_STARS = makeStars(11, 220, 3200, 900, 1.3, 3.6).map(s => ({ ...s, y: s.y - 650 }));
  const NIGHT_STARS = makeStars(23, 900, 3600, 3800, 1.3, 4.2).map(s => ({ ...s, y: s.y - 1300 }));
  const SUNP = [640, 262];

  // ---------- the hill (dusk with the Sun on the horizon / night) ----------
  function drawHill(ctx, st) {
    const cam = st.cam, night = st.night;
    screen(ctx); ctx.fillStyle = "#07051c"; ctx.fillRect(0, 0, W, H);
    setCam(ctx, cam);
    let g = ctx.createLinearGradient(0, -3600, 0, 330);
    if (night) {
      g.addColorStop(0, "#06060e"); g.addColorStop(0.45, "#08081a"); g.addColorStop(0.72, "#0c0e2c");
      g.addColorStop(0.9, "#141c52"); g.addColorStop(1, "#1c2a74");
    } else {
      g.addColorStop(0, "#06061a"); g.addColorStop(0.6, "#0d0c30"); g.addColorStop(0.8, "#22186a");
      g.addColorStop(0.93, "#5a2490"); g.addColorStop(1, "#8e2f8c");
    }
    ctx.fillStyle = g; ctx.fillRect(-3000, -4200, 6000, 4600);
    if (night) {
      g = ctx.createRadialGradient(-300, -800, 50, -300, -800, 1400);
      g.addColorStop(0, "rgba(90,60,200,0.30)"); g.addColorStop(1, "rgba(90,60,200,0)");
      ctx.fillStyle = g; ctx.fillRect(-3000, -4200, 6000, 4600);
      // milky way: soft stepped cloud band
      ctx.save(); ctx.translate(-150, -1250); ctx.rotate(-0.42);
      nebula(ctx, 0, 0, 2600, 170, ["#0b2236", "#0f4a5a", "#147a7a", "#9a2c8a"], 31, 1);
      ctx.restore();
      // the far nebula that the tilt arrives at
      nebula(ctx, 300, -1990, 1100, 170, ["#2a0c3a", "#5a1668", "#13807f", "#c0449a"], 41, 1);
      drawStars.noHalo = true; drawStars(ctx, NIGHT_STARS, 1, cam.s, 2.2); drawStars.noHalo = false;
    } else {
      drawStars(ctx, DUSK_STARS, 0.85, cam.s, 2.5);
      // flat cloud bands
      const cd = (st.t || 0) * 25;
      ctx.save(); ctx.translate(cd, 0);
      blobCloud(ctx, -620, -140, 900, 46, "#3a1c7e", 3, true);
      blobCloud(ctx, -560, -118, 640, 30, "#6a2a9a", 4, true);
      blobCloud(ctx, 980, -300, 820, 40, "#2c1670", 5, true);
      blobCloud(ctx, 940, -284, 520, 24, "#8a3496", 6, true);
      blobCloud(ctx, 120, -520, 700, 30, "#1e1258", 7, true);
      ctx.restore();
      // warm light only around the Sun
      g = ctx.createRadialGradient(SUNP[0], SUNP[1], 40, SUNP[0], SUNP[1], 520);
      g.addColorStop(0, "rgba(255,150,80,0.55)"); g.addColorStop(0.4, "rgba(255,110,90,0.16)"); g.addColorStop(1, "rgba(200,80,120,0)");
      ctx.fillStyle = g; ctx.fillRect(SUNP[0] - 600, SUNP[1] - 600, 1200, 1000);
      const sy = st.sunY == null ? SUNP[1] : st.sunY;
      halo(ctx, SUNP[0], sy, 96, "#ff9a3a", 33, 0.8, cam.s);
      { const gs = ctx.createRadialGradient(SUNP[0] - 20, sy - 25, 6, SUNP[0], sy, 96); gs.addColorStop(0, "#fff7b0"); gs.addColorStop(0.55, "#ffd23a"); gs.addColorStop(1, "#ff8a1e"); ctx.fillStyle = gs; ctx.beginPath(); ctx.arc(SUNP[0], sy, 96, 0, TAU); ctx.fill(); }
    }
    // far ridge: flat colour
    ctx.fillStyle = night ? "#161450" : "#1e1456";
    hillPath(ctx, [[-1800, 300], [-1100, 250], [-600, 292], [-150, 262], [300, 305], [700, 318], [1100, 290], [1800, 270]], 900); ctx.fill();
    // trees on the far ridge
    for (const [tx, th] of [[-980, 70], [-930, 52], [-880, 62], [-260, 58], [1060, 66], [1110, 50]]) {
      const ty = 262 + 22 + (tx < -500 ? -10 : 0);
      tree(ctx, tx, ty, th, night ? "#0f5f6e" : "#13707a", night ? "#0a3a52" : "#0c4158");
    }
    // mid hills
    ctx.fillStyle = night ? "#121350" : "#170f4c";
    hillPath(ctx, [[-1800, 370], [-1200, 330], [-800, 360], [-350, 340], [250, 380], [700, 352], [1200, 372], [1800, 340]], 900); ctx.fill();
    for (const [tx, th] of [[-820, 76], [-760, 104], [-700, 80], [-640, 60], [800, 70], [860, 100], [920, 72], [985, 88]]) tree(ctx, tx, 372, th, night ? "#118a8a" : "#169494", night ? "#0b4e66" : "#0d5a6e");
    // front hill
    ctx.fillStyle = night ? "#0d0c33" : "#110b36";
    ctx.beginPath(); ctx.moveTo(-1800, 1300); ctx.lineTo(-1800, 560);
    ctx.bezierCurveTo(-700, 330, -380, 150, 0, 148);
    ctx.bezierCurveTo(380, 150, 700, 330, 1800, 560); ctx.lineTo(1800, 1300); ctx.closePath(); ctx.fill();
    // soft lit top of the hill (a gradient pool, not a line)
    g = ctx.createRadialGradient(80, 160, 10, 80, 160, 420);
    g.addColorStop(0, night ? "rgba(110,140,255,0.22)" : "rgba(120,170,255,0.22)"); g.addColorStop(1, "rgba(110,140,255,0)");
    ctx.save(); ctx.clip(); ctx.fillStyle = g; ctx.fillRect(-400, 140, 1000, 500); ctx.restore();
    { const rg = ctx.createLinearGradient(-500, 0, 700, 0); rg.addColorStop(0, "rgba(150,170,255,0)"); rg.addColorStop(0.35, night ? "rgba(160,180,255,0.7)" : "rgba(255,170,150,0.6)"); rg.addColorStop(0.75, night ? "rgba(160,180,255,0.5)" : "rgba(255,190,140,0.8)"); rg.addColorStop(1, "rgba(255,190,140,0)");
      ctx.fillStyle = rg; ctx.beginPath(); ctx.moveTo(-700, 330); ctx.bezierCurveTo(-380, 150, -200, 148, 0, 148); ctx.bezierCurveTo(380, 150, 700, 330, 1000, 420);
      ctx.lineTo(1000, 425); ctx.bezierCurveTo(700, 337, 380, 156, 0, 154); ctx.bezierCurveTo(-200, 154, -380, 156, -700, 336); ctx.closePath(); ctx.fill(); }
    // rocks and grass
    rock(ctx, -360, 214, 34, night ? "#2a2c80" : "#33287e", night ? "#1a1a5a" : "#211a5c");
    rock(ctx, 330, 210, 24, night ? "#2a2c80" : "#33287e", night ? "#1a1a5a" : "#211a5c");
    rock(ctx, 520, 262, 40, night ? "#2a2c80" : "#33287e", night ? "#1a1a5a" : "#211a5c");
    ctx.fillStyle = night ? "#17185a" : "#1f165a";
    const sway = Math.sin((st.t || 0) * 1.3) * 5;
    for (let i = 0; i < 26; i++) {
      const tx = -900 + i * 75 + ((i * 37) % 23), ty = 152 + Math.pow(Math.abs(tx) / 700, 2) * 175 + 18;
      if (Math.abs(tx) < 90) continue;
      ctx.fillStyle = i % 3 ? (night ? "#1a1c66" : "#22186a") : (night ? "#0f4f5e" : "#13606a");
      ctx.beginPath(); ctx.moveTo(tx - 12, ty + 6); ctx.quadraticCurveTo(tx - 4, ty - 22, tx + sway, ty - 30 - (i % 4) * 5);
      ctx.quadraticCurveTo(tx + 4, ty - 18, tx + 12, ty + 6); ctx.fill();
    }
    telescope(ctx, 190, 168, night);
    for (const [fx, fy, fc] of [[-470, 205, "#e83a55"], [-430, 196, "#8a5af0"], [250, 190, "#e83a55"], [380, 214, "#36c6c6"], [470, 238, "#e83a55"], [-610, 250, "#36c6c6"], [-300, 178, "#e83a55"], [560, 268, "#e83a55"]]) {
      capsule(ctx, fx, fy, fx, fy - 18, 3, night ? "#123a5a" : "#174a5e");
      flatDisc(ctx, fx, fy - 20, 6, fc); flatDisc(ctx, fx, fy - 20, 2.5, "#ffe9a8");
    }
    if (night && st.moonA > 0) {
      ctx.globalAlpha = st.moonA;
      flatDisc(ctx, 600, -560, 70, "rgba(120,130,240,0.28)");
      flatDisc(ctx, 600, -560, 52, "#b9c2f2"); flatDisc(ctx, 593, -566, 46, "#e9ecff");
      flatDisc(ctx, 586, -545, 10, "rgba(120,130,210,0.55)"); flatDisc(ctx, 616, -578, 7, "rgba(120,130,210,0.55)");
      ctx.globalAlpha = 1;
    }
    // incoming light: streaks travel from each sky object down INTO the eye
    if (st.rays > 0 && st.tags) {
      const EYE = [16, -2];
      for (let i = 0; i < st.tags.length; i++) {
        const tg = st.tags[i];
        const p = clamp(st.rays * 1.6 - i * 0.2, 0, 1);
        if (p <= 0) continue;
        const sx = tg.x, sy = tg.y;
        const gr = ctx.createLinearGradient(sx, sy, EYE[0], EYE[1]);
        gr.addColorStop(0, rgba(tg.col, 0.0)); gr.addColorStop(1, rgba(tg.col, 0.55 * st.rayA));
        ctx.strokeStyle = gr; ctx.lineWidth = 5 / cam.s; ctx.lineCap = "round";
        ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(lerp(sx, EYE[0], p), lerp(sy, EYE[1], p)); ctx.stroke();
        // travelling packet
        const q = (st.rays * 2.2 + i * 0.27) % 1;
        if (st.rayA > 0.05) { const px = lerp(sx, EYE[0], q * p), py = lerp(sy, EYE[1], q * p); flatDisc(ctx, px, py, 9, rgba(tg.col, 0.35 * st.rayA)); flatDisc(ctx, px, py, 4.5, rgba("#ffffff", 0.95 * st.rayA)); }
      }
    }
    person(ctx, 0, 150, 1, st.look == null ? -0.12 : st.look, night, st.blink);
    // near foreground: big grass blades on a closer plane (parallax 1.6x camera)
    { const k = 1.6; screen(ctx); ctx.save(); ctx.translate(W / 2 - cam.x * cam.s * k, H / 2 - cam.y * cam.s * k); ctx.scale(cam.s * 1.3, cam.s * 1.3);
      ctx.fillStyle = night ? "#06061a" : "#08061c";
      for (let i = 0; i < 9; i++) { const bx = -1100 + i * 70 + (i % 3) * 20, by = 560, hh = 120 + (i * 53) % 90, sw = Math.sin((st.t || 0) * 1.1 + i) * 8;
        ctx.beginPath(); ctx.moveTo(bx - 16, by); ctx.quadraticCurveTo(bx - 6, by - hh * 0.6, bx + sw, by - hh); ctx.quadraticCurveTo(bx + 6, by - hh * 0.5, bx + 16, by); ctx.fill(); }
      for (let i = 0; i < 8; i++) { const bx = 620 + i * 75 + (i % 2) * 25, by = 560, hh = 110 + (i * 41) % 100, sw = Math.sin((st.t || 0) * 1.2 + i * 2) * 8;
        ctx.beginPath(); ctx.moveTo(bx - 16, by); ctx.quadraticCurveTo(bx - 6, by - hh * 0.6, bx + sw, by - hh); ctx.quadraticCurveTo(bx + 6, by - hh * 0.5, bx + 16, by); ctx.fill(); }
      ctx.restore(); }
    motes(ctx, st.t || 0, st.motes == null ? 1 : st.motes, 0, 0);
    setCam(ctx, cam);
    if (st.tags) {
      for (const tg of st.tags) {
        if (tg.a <= 0) continue;
        setCam(ctx, cam);
        if (tg.r > 0.5) {
          ctx.globalAlpha = tg.a;
          flatDisc(ctx, tg.x, tg.y, tg.r * 2.2, rgba(tg.col, 0.3));
          disc(ctx, tg.x, tg.y, tg.r, "#ffffff", tg.col, -0.2, -0.2);
          ctx.globalAlpha = 1;
        }
        const [sx, sy] = toScreen(cam, tg.x, tg.y);
        // short leader
        screen(ctx); ctx.globalAlpha = tg.a; ctx.strokeStyle = "rgba(220,230,255,0.6)"; ctx.lineWidth = 2;
        const ly = sy + tg.dy * 0.55, sgn = Math.sign(tg.dy);
        ctx.beginPath(); ctx.moveTo(sx, sy + sgn * (tg.r * cam.s + 14)); ctx.lineTo(sx, ly); ctx.stroke(); ctx.globalAlpha = 1;
        label(ctx, tg.t, sx, sy + tg.dy, 40, tg.a, { weight: 600, color: "#e9eeff" });
      }
      setCam(ctx, cam);
    }
  }

  // ---------- space ----------
  const SPACE_STARS = makeStars(5, 560, 3000, 1800, 1.3, 3.6);
  const HOOD_STARS = makeStars(77, 500, 2600, 1500, 1.3, 4.2);
  const DEEP_STARS = makeStars(91, 500, 2600, 1500, 1.2, 3.0);
  const FAR_GAL = (() => { const r = prng(55), a = []; for (let i = 0; i < 60; i++) a.push({ x: (r() - 0.5) * 2200, y: (r() - 0.5) * 1200, w: 7 + r() * 20, t: 0.3 + r() * 0.4, rot: r() * 3, c: ["#7f6bff", "#c46be0", "#5fd6e6", "#9a8cff"][(r() * 4) | 0] }); return a; })();

  function spaceBg(ctx) {
    screen(ctx);
    const g = ctx.createRadialGradient(W * 0.5, H * 0.45, 80, W * 0.5, H * 0.5, W * 0.75);
    g.addColorStop(0, "#100c26"); g.addColorStop(0.55, "#09081a"); g.addColorStop(1, "#06060c");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  }
  function earth(ctx, x, y, r, flash) {
    halo(ctx, x, y, r, "#45c8e8", 30, 0.45 + 0.4 * (flash || 0), 1);
    disc(ctx, x, y, r, "#6fe6f0", "#1a5aa8", 0.35, -0.25);
    ctx.save(); ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.clip();
    ctx.fillStyle = "#58c848";
    const blob = (pts) => { ctx.beginPath(); ctx.moveTo(x + pts[0][0] * r, y + pts[0][1] * r); for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i]; ctx.quadraticCurveTo(x + a[0] * r, y + a[1] * r, x + (a[0] + b[0]) / 2 * r, y + (a[1] + b[1]) / 2 * r); } ctx.closePath(); ctx.fill(); };
    blob([[-0.7, -0.5], [-0.2, -0.75], [0.1, -0.45], [-0.1, -0.1], [-0.45, 0.05], [-0.8, -0.15]]);
    blob([[0.25, 0.05], [0.6, -0.1], [0.75, 0.3], [0.45, 0.7], [0.2, 0.45]]);
    blob([[-0.55, 0.45], [-0.25, 0.4], [-0.15, 0.7], [-0.5, 0.8]]);
    ctx.fillStyle = "rgba(235,248,255,0.55)";
    ctx.beginPath(); ctx.ellipse(x + r * 0.1, y - r * 0.62, r * 0.32, r * 0.09, 0.15, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.ellipse(x + r * 0.45, y + r * 0.2, r * 0.18, r * 0.07, -0.3, 0, TAU); ctx.fill();
    const g = ctx.createRadialGradient(x + r * 0.55, y - r * 0.2, r * 0.3, x + r * 0.2, y, r * 1.6);
    g.addColorStop(0, "rgba(10,8,40,0)"); g.addColorStop(0.55, "rgba(10,8,50,0.25)"); g.addColorStop(1, "rgba(10,8,50,0.8)");
    ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r);
    ctx.fillStyle = "rgba(200,245,255,0.55)"; ctx.beginPath(); ctx.arc(x, y, r, -0.8, 0.8); ctx.arc(x - r * 0.035, y, r * 0.975, 0.8, -0.8, true); ctx.fill();
    ctx.restore();
  }
  function moon(ctx, x, y, r) {
    halo(ctx, x, y, r, "#c9cdfa", 22, 0.45, 1);
    disc(ctx, x, y, r, "#f4f2ff", "#8f8ed0", 0.4, -0.2);
    flatDisc(ctx, x - r * 0.2, y + r * 0.25, r * 0.22, "rgba(120,118,190,0.6)");
    flatDisc(ctx, x + r * 0.3, y - r * 0.3, r * 0.14, "rgba(120,118,190,0.5)");
  }
  function planet(ctx, x, y, r, inner, outer) { disc(ctx, x, y, r, inner, outer, 0.4, -0.2); ctx.fillStyle = "rgba(255,240,240,0.85)"; ctx.beginPath(); ctx.arc(x, y, r, -1.1, 1.1); ctx.arc(x - r * 0.12, y, r * 0.95, 1.1, -1.1, true); ctx.fill(); }
  // a comet-like light packet: bright head + fading tail
  function photon(ctx, x, y, ang, len, camS) {
    const cx = Math.cos(ang), cy = Math.sin(ang);
    const tx = x - cx * len, ty = y - cy * len;
    const g = ctx.createLinearGradient(tx, ty, x, y);
    g.addColorStop(0, "rgba(255,230,170,0)"); g.addColorStop(0.7, "rgba(255,240,200,0.55)"); g.addColorStop(1, "rgba(255,252,235,1)");
    ctx.fillStyle = g; ctx.beginPath();
    const w = 9 / camS, nx = -cy * w, ny = cx * w;
    ctx.moveTo(tx, ty); ctx.lineTo(x + nx, y + ny); ctx.arc(x, y, w, ang + Math.PI / 2, ang - Math.PI / 2, true); ctx.closePath(); ctx.fill();
    halo(ctx, x, y, 8 / camS, "#fff0b8", 33, 0.85, camS);
    flatDisc(ctx, x, y, 8 / camS, "#fffdf2");
  }
  function lightLine(ctx, pts, prog, col, w, camS) {
    if (prog <= 0) return;
    ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = w / camS; ctx.lineCap = "round";
    ctx.beginPath();
    const N = pts.length - 1, upto = prog * N;
    ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i <= Math.ceil(upto); i++) {
      const f = Math.min(1, upto - (i - 1));
      ctx.lineTo(lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f));
    }
    ctx.stroke(); ctx.restore();
  }
  function curve(x1, y1, x2, y2, bend, n) {
    const mx = (x1 + x2) / 2, my = (y1 + y2) / 2 - bend, a = [];
    for (let i = 0; i <= n; i++) { const t = i / n; a.push([(1 - t) * (1 - t) * x1 + 2 * (1 - t) * t * mx + t * t * x2, (1 - t) * (1 - t) * y1 + 2 * (1 - t) * t * my + t * t * y2]); }
    return a;
  }
  // spiral galaxy built from soft gradient arms (not beads)
  function galaxy(ctx, x, y, R, tilt, rot, armCol, coreCol, alpha, camS, dust, noHalo) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(1, tilt); ctx.globalAlpha *= alpha;
    let g = ctx.createRadialGradient(0, 0, 0, 0, 0, R);
    g.addColorStop(0, rgba(coreCol, 0.95)); g.addColorStop(0.25, rgba(armCol, 0.55)); g.addColorStop(0.7, rgba(armCol, 0.18)); g.addColorStop(1, rgba(armCol, 0));
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, R, 0, TAU); ctx.fill();
    for (let arm = 0; arm < 2; arm++) {
      ctx.save(); ctx.rotate(arm * Math.PI);
      ctx.beginPath();
      for (let i = 0; i <= 40; i++) { const t = i / 40, a = t * 3.4, rr = R * (0.15 + 0.8 * t); const px = Math.cos(a) * rr, py = Math.sin(a) * rr; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); }
      for (let i = 40; i >= 0; i--) { const t = i / 40, a = t * 3.4 - 0.5 * (1 - t) - 0.25, rr = R * (0.1 + 0.7 * t); ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); }
      ctx.closePath();
      g = ctx.createRadialGradient(0, 0, R * 0.1, 0, 0, R);
      g.addColorStop(0, rgba(coreCol, 0.7)); g.addColorStop(1, rgba(armCol, 0.15));
      ctx.fillStyle = g; ctx.fill(); ctx.restore();
    }
    if (dust) { ctx.fillStyle = "rgba(20,10,50,0.45)"; ctx.beginPath(); ctx.ellipse(0, R * 0.12, R * 0.75, R * 0.08, 0, 0, TAU); ctx.fill(); }
    ctx.restore();
    if (!noHalo) halo(ctx, x, y, R * 0.07, "#ffffff", 33, 0.85 * alpha, camS);
    flatDisc(ctx, x, y, R * 0.06, rgba("#fffaff", alpha));
  }

  const BELT = (() => { const r = prng(99), a = []; for (let i = 0; i < 160; i++) { const ang = -0.9 + r() * 1.8; const R = 1250 + r() * 180; a.push({ x: -R * Math.cos(ang) - 120, y: R * Math.sin(ang) * 0.55, r: 3 + r() * 9, rot: r() * 3, c: ["#7a68c0", "#5a4aa0", "#9a88e0", "#3a9aa6", "#d0465a", "#b83a4e"][(r() * 4) | 0] }); } return a; })();
  const SUN = [700, 0], EARTH = [-560, 0], MOON = [-560 - 190, -95];
  const MERC = [380, 0], VENUS = [40, 0];
  function drawSpace(ctx, st) {
    spaceBg(ctx);
    // ---- layer E: Sun - Earth - Moon ----
    if (st.aE > 0) {
      const cam = st.camE; ctx.globalAlpha = st.aE; setCam(ctx, cam);
      nebula(ctx, -380, -430, 1400, 130, ["#0b2c3c", "#0f4f5e", "#13807f", "#3cc2b4"], 61, 1);
      nebula(ctx, 420, 470, 1300, 120, ["#2a0c3a", "#4a1458", "#7a1f78", "#c0449a"], 62, 1);
      for (const a of BELT) { a.x = a.x0 == null ? (a.x0 = a.x) : a.x0; ctx.save(); ctx.translate((st.t || 0) * 10, (st.t || 0) * -12); ctx.fillStyle = a.c; ctx.beginPath(); ctx.ellipse(a.x, a.y, a.r, a.r * 0.7, a.rot + (st.t || 0) * 0.4, 0, TAU); ctx.fill(); ctx.restore(); }
      planet(ctx, -1000, 300, 30, "#ff8a7a", "#b8283a");
      drawStars(ctx, SPACE_STARS, 0.85, cam.s, 2.2);
      halo(ctx, SUN[0], SUN[1], 170, "#ff8a2a", 40, 0.85, cam.s);
      for (let i = 0; i < 9; i++) { const a = i / 9 * TAU + (st.t || 0) * 0.3, rr = 170 * (1.03 + 0.05 * Math.sin(i * 2.3)); ctx.fillStyle = "rgba(255,170,40,0.85)"; ctx.beginPath(); ctx.ellipse(SUN[0] + Math.cos(a) * rr, SUN[1] + Math.sin(a) * rr, 26, 12, a, 0, TAU); ctx.fill(); }
      { const gs = ctx.createRadialGradient(SUN[0] - 40, SUN[1] - 20, 10, SUN[0], SUN[1], 170); gs.addColorStop(0, "#fff7b0"); gs.addColorStop(0.55, "#ffd23a"); gs.addColorStop(1, "#ff8a1e"); ctx.fillStyle = gs; ctx.beginPath(); ctx.arc(SUN[0], SUN[1], 170, 0, TAU); ctx.fill(); }
      for (let i = 0; i < 5; i++) { const a = i * 1.7 + (st.t || 0) * 0.08; flatDisc(ctx, SUN[0] + Math.cos(a) * 95, SUN[1] + Math.sin(a) * 70, 14 + i * 3, "rgba(255,240,160,0.45)"); }
      flatDisc(ctx, SUN[0] - 50, SUN[1] + 60, 22, "rgba(255,200,90,0.55)");
      planet(ctx, MERC[0], MERC[1] - 120, 12, "#d9c6ff", "#7a62c8");
      planet(ctx, VENUS[0], VENUS[1] + 140, 20, "#ffe3f0", "#c26aa8");
      earth(ctx, EARTH[0], EARTH[1], 66, st.flash);
      if (st.ring > 0 && st.ring < 1) { ctx.strokeStyle = `rgba(255,240,200,${0.7 * (1 - st.ring)})`; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(EARTH[0], EARTH[1], 70 + st.ring * 90, 0, TAU); ctx.stroke(); }
      moon(ctx, MOON[0], MOON[1], 18);
      const a = [SUN[0] - 180, 0], b = [EARTH[0] + 72, 0];
      if (st.phot > 0) {
        const p = Math.min(st.phot, 1);
        lightLine(ctx, [a, b], p, `rgba(255,215,150,${0.35 * (st.lineA == null ? 1 : st.lineA)})`, 5, cam.s);
        if (st.phot < 1) photon(ctx, lerp(a[0], b[0], p), 0, Math.PI, 150 / cam.s, cam.s);
      }
      if (st.moonPath > 0) {
        const p = Math.min(st.moonPath, 1);
        const m0 = [MOON[0] + 14, MOON[1] + 10], e0 = [EARTH[0] - 46, EARTH[1] - 40];
        lightLine(ctx, [m0, e0], st.moonLine, "rgba(210,220,255,0.4)", 4, cam.s);
        if (p < 1) { const q = [lerp(m0[0], e0[0], p), lerp(m0[1], e0[1], p)]; photon(ctx, q[0], q[1], Math.atan2(e0[1] - m0[1], e0[0] - m0[0]), 40 / cam.s, cam.s); }
      }
      ctx.globalAlpha = 1;
      if (st.timerA > 0) {
        const secs = Math.round(500 * clamp(st.timer, 0, 1));
        const m = Math.floor(secs / 60), s = secs % 60;
        label(ctx, `${m}:${String(s).padStart(2, "0")}`, W / 2 + (st.lblDx || 0), 250, 150, st.timerA * st.aE, { weight: 700 });
        label(ctx, "minutes of light travel", W / 2 + (st.lblDx || 0), 345, 40, st.timerA * st.aE * 0.85, { weight: 500, color: "#c3c9ff" });
      }
      if (st.moonLblA > 0) { const [sx, sy] = toScreen(cam, (MOON[0] + EARTH[0]) / 2, (MOON[1] + EARTH[1]) / 2); label(ctx, "1.3 s", sx - 40, sy - 210, 120, st.moonLblA * st.aE, { weight: 700 }); }
    }
    motes(ctx, st.t || 0, 0.8 * Math.max(st.aE, 0), 0, 0);
    // ---- layer N: solar neighbourhood ----
    if (st.aN > 0) {
      const cam = st.camN; ctx.globalAlpha = st.aN; setCam(ctx, cam);
      nebula(ctx, 560, -360, 1100, 150, ["#0b2c3c", "#0f5464", "#16897f", "#46c9b0"], 71, 1);
      nebula(ctx, -600, 400, 1100, 140, ["#2a0c3a", "#521460", "#8a2280", "#d0509e"], 72, 1);
      nebula(ctx, 700, 420, 600, 70, ["#0d2a3a", "#145a64"], 73, 1);
      drawStars(ctx, HOOD_STARS, 1, cam.s, 2.6);
      halo(ctx, 0, 0, 12, "#ffb347", 33, 0.85, cam.s); disc(ctx, 0, 0, 12, "#fff6d0", "#ffb347");
      for (const [rx, ry, rr] of [[620, 260, 11], [-200, -330, 9], [880, -60, 10], [-860, -200, 12], [300, 380, 9], [-700, -420, 8], [180, -120, 7], [-980, 120, 10]]) { flatDisc(ctx, rx, ry, rr * 1.15, "#ff4a5a"); flatDisc(ctx, rx - rr * 0.3, ry - rr * 0.3, rr * 0.45, "#ffb0b0"); }
      const P = [-430, 170];
      lightLine(ctx, curve(P[0] + 20, P[1] - 10, -16, 6, 60, 40), st.proxPath, "rgba(255,170,180,0.55)", 4, cam.s);
      if (st.proxA > 0) {
        ctx.globalAlpha = st.aN * st.proxA;
        flatDisc(ctx, P[0], P[1], 70, "rgba(240,60,80,0.3)"); flatDisc(ctx, P[0], P[1], 40, "rgba(240,60,80,0.4)");
        halo(ctx, P[0], P[1], 15, "#ff5a6e", 33, 0.85, cam.s); disc(ctx, P[0], P[1], 15, "#ffe0e0", "#ff4a62");
      }
      ctx.globalAlpha = 1;
      motes(ctx, st.t || 0, 0.7 * st.aN, -200, 200);
      if (st.proxLblA > 0) label(ctx, "4.2 years", W / 2 + 120, 300, 130, st.proxLblA * st.aN, { weight: 700 });
      if (st.proxNameA > 0) {
        const [sx, sy] = toScreen(cam, P[0], P[1]); label(ctx, "Proxima Centauri", Math.max(sx, 260), sy - 110, 40, st.proxNameA * st.aN, { weight: 600, color: "#ffc6cf" });
        const [ux, uy] = toScreen(cam, 0, 0); label(ctx, "Sun", ux, uy - 70, 38, st.proxNameA * st.aN, { weight: 600, color: "#ffe2a8" });
      }
    }
    // ---- layer G: galaxies ----
    if (st.aG > 0) {
      screen(ctx); ctx.globalAlpha = st.aG; ctx.fillStyle = "#08071a"; ctx.fillRect(0, 0, W, H);
      const cam = st.camG; setCam(ctx, cam);
      drawStars(ctx, DEEP_STARS, 0.7, cam.s, 99);
      for (const f of FAR_GAL) { const fx = f.x + (st.t || 0) * 6; ctx.save(); ctx.translate(fx, f.y); ctx.rotate(f.rot + (st.t || 0) * 0.03); ctx.fillStyle = rgba(f.c, 0.6); ctx.beginPath(); ctx.ellipse(0, 0, f.w, f.w * f.t, 0, 0, TAU); ctx.fill(); ctx.fillStyle = "rgba(255,245,255,0.95)"; ctx.beginPath(); ctx.ellipse(0, 0, f.w * 0.22, f.w * f.t * 0.3, 0, 0, TAU); ctx.fill(); ctx.restore(); }
      nebula(ctx, -100, 430, 1700, 110, ["#2a0c3a", "#4a1458", "#7a1f78", "#c0449a"], 81, 1);
      nebula(ctx, 300, -420, 1300, 90, ["#0b2c3c", "#0f5464", "#16897f"], 82, 1);
      const MW = [-470, 40], AN = [470, -60];
      galaxy(ctx, MW[0], MW[1], 250, 0.55, -0.25 + (st.t || 0) * 0.04, "#4a7bff", "#d8f2ff", 1, cam.s, false);
      halo(ctx, MW[0] + 70, MW[1] - 10, 6, "#ffe08a", 20, 0.9, cam.s); flatDisc(ctx, MW[0] + 70, MW[1] - 10, 6, "#fff2c0");
      galaxy(ctx, AN[0], AN[1], 230, 0.3, 0.55 + (st.t || 0) * 0.03, "#b25be6", "#ffe6ff", 0.75 * st.andA, cam.s, true);
      ctx.globalAlpha = st.aG;
      lightLine(ctx, curve(AN[0] - 40, AN[1] + 10, MW[0] + 76, MW[1] - 12, 120, 50), st.andPath, "rgba(230,190,255,0.5)", 4, cam.s);
      if (st.andPath > 0 && st.andPath < 1) { const pts = curve(AN[0] - 40, AN[1] + 10, MW[0] + 76, MW[1] - 12, 120, 50); const k = Math.floor(st.andPath * 50); const q = pts[k], q2 = pts[Math.min(50, k + 1)]; photon(ctx, q[0], q[1], Math.atan2(q2[1] - q[1], q2[0] - q[0]), 60 / cam.s, cam.s); }
      ctx.globalAlpha = 1;
      if (st.andNameA > 0) {
        const [sx, sy] = toScreen(cam, AN[0], AN[1]); label(ctx, "Andromeda", sx, sy - 130, 44, st.andNameA * st.aG, { weight: 600, color: "#f0c8ff" });
        const [mx, my] = toScreen(cam, MW[0], MW[1]); label(ctx, "You are here", mx, my - 170, 40, st.andNameA * st.aG, { weight: 600, color: "#bfe0ff" });
      }
      motes(ctx, st.t || 0, 0.6 * st.aG, 300, 0);
      if (st.andLblA > 0) label(ctx, "2,500,000 years", W / 2, 250, 120, st.andLblA * st.aG, { weight: 700 });
    }
  }

  function bind(canvas, state, drawFn) {
    const ctx = canvas.getContext("2d");
    return { ctx, redraw: () => drawFn(ctx, state) };
  }
  function setDrift(dx) { NEB_DX = dx; }
  window.KW = { setDrift, W, H, prng, clamp, lerp, drawHill, drawSpace, bind };
})();
