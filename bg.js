// ascii topographic map: contour lines of a slowly drifting noise field, drawn with - | / \ along the contour.
// the cursor raises a hill (contours ring around it); scrolling pans the terrain (parallax).
(() => {
  const c = document.getElementById("bg"), g = c.getContext("2d");
  const CELL = 14, S = .035, LEVELS = 3, SPEED = .025, PARALLAX = .3, SIGMA = 5, LV = 16, CH = "-|/\\", COL = 1080, RAMP = 200;
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // 2d perlin noise
  const P = new Uint8Array(512), GX = [], GY = [];
  { const p = [...Array(256).keys()];
    for (let i = 255; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [p[i], p[j]] = [p[j], p[i]]; }
    for (let i = 0; i < 512; i++) P[i] = p[i & 255];
    for (let k = 0; k < 8; k++) { GX.push(Math.cos(k * Math.PI / 4)); GY.push(Math.sin(k * Math.PI / 4)); } }
  const fade = t => t * t * t * (t * (t * 6 - 15) + 10);
  const noise = (x, y) => {
    const X = Math.floor(x), Y = Math.floor(y), xf = x - X, yf = y - Y, xi = X & 255, yi = Y & 255;
    const h00 = P[P[xi] + yi] & 7, h10 = P[P[xi + 1] + yi] & 7, h01 = P[P[xi] + yi + 1] & 7, h11 = P[P[xi + 1] + yi + 1] & 7;
    const a = GX[h00] * xf + GY[h00] * yf, b = GX[h10] * (xf - 1) + GY[h10] * yf;
    const d = GX[h01] * xf + GY[h01] * (yf - 1), e = GX[h11] * (xf - 1) + GY[h11] * (yf - 1);
    const u = fade(xf), v = fade(yf);
    return a + (b - a) * u + (d - a + (a - b - d + e) * u) * v;
  };

  let dpr, ts, W, H, h, vig, atlas, raf = 0, last = 0;
  let mouse = null, mx = 0, my = 0, amp = 0;
  const build = () => {
    dpr = devicePixelRatio || 1;
    c.width = innerWidth * dpr; c.height = innerHeight * dpr;
    ts = Math.round(CELL * dpr);
    W = Math.ceil(c.width / ts); H = Math.ceil(c.height / ts);
    h = new Float32Array((W + 1) * (H + 1));
    // per column: 0 inside the 1080px text column .. 1 once RAMP px outside it (smoothstep)
    vig = Float32Array.from({ length: W }, (_, i) => {
      const d = Math.min(1, Math.max(0, (Math.abs((i + .5) * ts / dpr - innerWidth / 2) - COL / 2) / RAMP));
      return d * d * (3 - 2 * d);
    });
    // atlas: one column per char, one row per brightness level
    atlas = document.createElement("canvas");
    atlas.width = ts * CH.length; atlas.height = ts * LV;
    const a = atlas.getContext("2d");
    a.font = `500 ${ts}px 'JetBrains Mono', monospace`; a.textBaseline = "middle"; a.textAlign = "center";
    for (let l = 1; l < LV; l++) {
      const k = l / (LV - 1);
      a.globalAlpha = .15 + .85 * k; a.fillStyle = `hsl(182 ${30 + 20 * k}% ${22 + 50 * k * k}%)`;
      for (let q = 0; q < CH.length; q++) a.fillText(CH[q], (q + .5) * ts, (l + .5) * ts);
    }
    draw(performance.now());
  };

  const draw = now => {
    const t = reduce ? 0 : now / 1000 * SPEED, oy = scrollY / CELL * PARALLAX, W1 = W + 1;
    const cx = mx * dpr / ts, cy = my * dpr / ts, s2 = 2 * SIGMA * SIGMA;
    for (let j = 0; j <= H; j++) for (let i = 0; i <= W; i++) {
      const x = i * S, y = (j + oy) * S;
      let v = noise(x + t, y - t * .4) + .5 * noise(x * 2.1 - t * 1.3 + 31, y * 2.1 + t + 17);
      if (amp > .001) v += amp * 1.4 * Math.exp(-((i - cx) ** 2 + (j - cy) ** 2) / s2);
      h[j * W1 + i] = v * LEVELS;
    }
    g.clearRect(0, 0, c.width, c.height);
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
      const k = j * W1 + i, a = h[k], b = h[k + 1], d = h[k + W1], e = h[k + W1 + 1];
      const hi = Math.max(a, b, d, e), lvl = Math.floor(hi);
      if (lvl === Math.floor(Math.min(a, b, d, e))) continue; // no contour crosses this cell
      // pick the char that runs along the contour (perpendicular to the gradient)
      const gx = b + e - a - d, gy = d + e - a - b, ax = Math.abs(gx), ay = Math.abs(gy);
      const q = ax > 2.4 * ay ? 1 : ay > 2.4 * ax ? 0 : gx * gy > 0 ? 2 : 3;
      const major = ((lvl % 3) + 3) % 3 === 0;
      const glow = amp * Math.exp(-((i + .5 - cx) ** 2 + (j + .5 - cy) ** 2) / (s2 * 4));
      const v = vig[i], br = (major ? .6 : .26) * (.12 + .88 * v) + glow * (.15 + .85 * v);
      const l = Math.min(LV - 1, Math.round(br * (LV - 1)));
      if (l) g.drawImage(atlas, q * ts, l * ts, ts, ts, i * ts, j * ts, ts, ts);
    }
  };

  const frame = now => {
    raf = 0;
    // hill follows the pointer exactly; only its height fades in/out (frame-rate independent)
    const dt = Math.min(.1, (now - last) / 1000), target = mouse ? 1 : 0;
    last = now;
    amp += (target - amp) * (1 - Math.exp(-dt * 6));
    draw(now);
    if (!reduce || Math.abs(amp - target) > .01) wake();
  };
  const wake = () => { raf ||= requestAnimationFrame(frame); };
  addEventListener("pointermove", e => {
    mouse = [mx = e.clientX, my = e.clientY]; wake();
  });
  document.documentElement.addEventListener("pointerleave", () => { mouse = null; wake(); });
  addEventListener("scroll", () => { if (reduce) draw(0); }, { passive: true });
  addEventListener("resize", build);
  build();
  document.fonts.ready.then(build);
  wake();
})();
