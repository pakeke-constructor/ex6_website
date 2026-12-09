(() => {
  const c = document.getElementById("bg"), g = c.getContext("2d");
  const CELL = 16, R = 9, DECAY = .9, LEVELS = 12;
  const CHARS = "01<>/\\|[]{}=+*#%$&";
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // glyph[i] = fixed char per cell. vig[i] = 0 in the centre .. 1 at the edges.
  // heat[i] = how lit a cell is; decays each frame, so the cursor leaves a trail. hot = cells with heat > 0.
  let dpr, W, H, ts, glyph, vig, heat, mark, hot = [], base, atlas, mouse = null, raf = 0;
  const build = () => {
    dpr = devicePixelRatio || 1;
    c.width = innerWidth * dpr; c.height = innerHeight * dpr;
    ts = Math.round(CELL * dpr);
    W = Math.ceil(c.width / ts); H = Math.ceil(c.height / ts);
    glyph = Uint8Array.from({ length: W * H }, () => Math.random() * CHARS.length | 0);
    vig = Float32Array.from({ length: W * H }, (_, i) =>
      Math.min(1, Math.max(0, (Math.hypot((i % W + .5) / W * 2 - 1, ((i / W | 0) + .5) / H * 2 - 1) / Math.SQRT2 - .35) / .5)));
    heat = new Float32Array(W * H); mark = new Uint8Array(W * H); hot = [];
    const font = `700 ${ts}px 'JetBrains Mono', monospace`;
    // static faint grid, vignetted
    base = document.createElement("canvas");
    base.width = c.width; base.height = c.height;
    let a = base.getContext("2d");
    a.font = font; a.textBaseline = "middle"; a.textAlign = "center"; a.fillStyle = "#198030";
    for (let i = 0; i < W * H; i++) {
      a.globalAlpha = vig[i] ** 2 * (.1 + Math.random() * .3);
      a.fillText(CHARS[glyph[i]], (i % W + .5) * ts, ((i / W | 0) + .5) * ts);
    }
    // lit tiles: one row per brightness level, one column per char
    atlas = document.createElement("canvas");
    atlas.width = ts * CHARS.length; atlas.height = ts * LEVELS;
    a = atlas.getContext("2d");
    a.font = font; a.textBaseline = "middle"; a.textAlign = "center";
    for (let l = 0; l < LEVELS; l++) {
      const k = (l + 1) / LEVELS;
      a.globalAlpha = k; a.fillStyle = `hsl(132 60% ${35 + 50 * k * k}%)`;
      for (let ch = 0; ch < CHARS.length; ch++) a.fillText(CHARS[ch], (ch + .5) * ts, (l + .5) * ts);
    }
    g.clearRect(0, 0, c.width, c.height);
    g.drawImage(base, 0, 0);
    wake();
  };
  const frame = now => {
    raf = 0;
    const t = reduce ? 0 : now / 1000, next = [];
    for (const i of hot) {
      heat[i] *= DECAY;
      if (heat[i] > .03) { next.push(i); mark[i] = 1; } else heat[i] = 0;
    }
    if (mouse) {
      // rippling rings around the cursor
      const mx = mouse[0] * dpr / ts, my = mouse[1] * dpr / ts;
      for (let y = Math.max(0, my - R | 0); y <= Math.min(H - 1, my + R); y++)
        for (let x = Math.max(0, mx - R | 0); x <= Math.min(W - 1, mx + R); x++) {
          const d = Math.hypot(x + .5 - mx, y + .5 - my);
          if (d >= R) continue;
          const i = y * W + x, f = (1 - d / R) ** 2 * (.7 + .3 * Math.cos(d * 1.3 - t * 6));
          if (f > heat[i]) heat[i] = f;
          if (!mark[i] && heat[i] > .03) { next.push(i); mark[i] = 1; }
        }
    }
    hot = next;
    g.clearRect(0, 0, c.width, c.height);
    g.drawImage(base, 0, 0);
    for (const i of hot) {
      mark[i] = 0;
      // dimmer in the centre so it doesn't fight the text
      const l = Math.min(LEVELS - 1, heat[i] * (.55 + .45 * vig[i]) * LEVELS | 0);
      g.drawImage(atlas, glyph[i] * ts, l * ts, ts, ts, i % W * ts, (i / W | 0) * ts, ts, ts);
    }
    if (hot.length || (mouse && !reduce)) wake();
  };
  const wake = () => { raf ||= requestAnimationFrame(frame); };
  addEventListener("pointermove", e => { mouse = [e.clientX, e.clientY]; wake(); });
  document.documentElement.addEventListener("pointerleave", () => { mouse = null; });
  addEventListener("resize", build);
  build();
  document.fonts.ready.then(build);
})();
