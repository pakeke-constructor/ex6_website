(() => {
  const c = document.getElementById("bg"), g = c.getContext("2d");
  const CELL = 16, R = 9, DECAY = .9;
  const RAMP = " .,:-=+*#%@", N = RAMP.length;
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // base[i] = resting brightness (0..1), higher towards the edges. vig[i] = 0 in the centre .. 1 at the edges.
  // heat[i] = extra brightness from cursor/noise; decays each frame. hot = cells with heat > 0.
  // a cell's brightness picks both its char (RAMP) and colour.
  let dpr, W, H, ts, base, vig, heat, mark, hot = [], bg, atlas, mouse = null, raf = 0;
  const lvl = v => Math.min(N - 1, Math.round(v * (N - 1)));
  const build = () => {
    dpr = devicePixelRatio || 1;
    c.width = innerWidth * dpr; c.height = innerHeight * dpr;
    ts = Math.round(CELL * dpr);
    W = Math.ceil(c.width / ts); H = Math.ceil(c.height / ts);
    vig = Float32Array.from({ length: W * H }, (_, i) =>
      Math.min(1, Math.max(0, (Math.hypot((i % W + .5) / W * 2 - 1, ((i / W | 0) + .5) / H * 2 - 1) / Math.SQRT2 - .35) / .5)));
    base = Float32Array.from(vig, v => v * v * (.05 + Math.random() * .3));
    heat = new Float32Array(W * H); mark = new Uint8Array(W * H); hot = [];
    // one tile per brightness level
    atlas = document.createElement("canvas");
    atlas.width = ts * N; atlas.height = ts;
    let a = atlas.getContext("2d");
    a.font = `700 ${ts}px 'JetBrains Mono', monospace`; a.textBaseline = "middle"; a.textAlign = "center";
    for (let l = 1; l < N; l++) {
      const k = l / (N - 1);
      a.globalAlpha = .2 + .8 * k; a.fillStyle = `hsl(182 42% ${24 + 46 * k * k}%)`;
      a.fillText(RAMP[l], (l + .5) * ts, ts / 2);
    }
    // static resting grid
    bg = document.createElement("canvas");
    bg.width = c.width; bg.height = c.height;
    a = bg.getContext("2d");
    for (let i = 0; i < W * H; i++) {
      const l = lvl(base[i]);
      if (l) a.drawImage(atlas, l * ts, 0, ts, ts, i % W * ts, (i / W | 0) * ts, ts, ts);
    }
    g.clearRect(0, 0, c.width, c.height);
    g.drawImage(bg, 0, 0);
    wake();
  };
  const heatUp = (i, f) => {
    if (f > heat[i]) heat[i] = f;
    if (!mark[i]) { hot.push(i); mark[i] = 1; }
  };
  const frame = now => {
    raf = 0;
    const t = now / 1000;
    if (!reduce) {
      // faint flicker: a few edge cells briefly step up a level
      for (let k = W * H / 2500; k > 0; k--) {
        const i = Math.random() * W * H | 0;
        if (vig[i] > .3) heatUp(i, .08 + Math.random() * .08);
      }
    }
    if (mouse) {
      // rippling rings around the cursor
      const mx = mouse[0] * dpr / ts, my = mouse[1] * dpr / ts;
      for (let y = Math.max(0, my - R | 0); y <= Math.min(H - 1, my + R); y++)
        for (let x = Math.max(0, mx - R | 0); x <= Math.min(W - 1, mx + R); x++) {
          const d = Math.hypot(x + .5 - mx, y + .5 - my);
          if (d < R) heatUp(y * W + x, (1 - d / R) ** 2 * (.7 + .3 * Math.cos(d * 1.3 - (reduce ? 0 : t * 6))));
        }
    }
    g.clearRect(0, 0, c.width, c.height);
    g.drawImage(bg, 0, 0);
    const next = [];
    for (const i of hot) {
      // dimmer in the centre so it doesn't fight the text
      const l = lvl(base[i] + heat[i] * (.55 + .45 * vig[i])), x = i % W * ts, y = (i / W | 0) * ts;
      g.clearRect(x, y, ts, ts);
      if (l) g.drawImage(atlas, l * ts, 0, ts, ts, x, y, ts, ts);
      heat[i] *= DECAY;
      if (heat[i] > .02) next.push(i); else { heat[i] = 0; mark[i] = 0; }
    }
    hot = next;
    if (hot.length || !reduce) wake();
  };
  const wake = () => { raf ||= requestAnimationFrame(frame); };
  addEventListener("pointermove", e => { mouse = [e.clientX, e.clientY]; wake(); });
  document.documentElement.addEventListener("pointerleave", () => { mouse = null; });
  addEventListener("resize", build);
  build();
  document.fonts.ready.then(build);
})();
