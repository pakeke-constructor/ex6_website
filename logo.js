(async () => {
  const pre = document.querySelector(".logo");
  await document.fonts.load("700 100px 'JetBrains Mono'");
  const c = document.createElement("canvas"), g = c.getContext("2d", { willReadFrequently: true });
  c.width = 1200; c.height = 400;
  g.font = "700 300px 'JetBrains Mono'";
  g.fillStyle = "#fff";
  g.fillText("ex6", 20, 320);
  const px = g.getImageData(0, 0, c.width, c.height).data;
  let x0 = c.width, x1 = 0, y0 = c.height, y1 = 0;
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) if (px[(y * c.width + x) * 4 + 3] > 0) {
    x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
  }
  const W = 46, cw = (x1 - x0 + 1) / W, ch = cw / 0.6, H = Math.ceil((y1 - y0 + 1) / ch);
  const RAMP = " #█", NOISE = "01<>/\\|[]{}=+*#%$&";
  const cov = [];
  for (let r = 0; r < H; r++) for (let q = 0; q < W; q++) {
    let sum = 0, n = 0;
    for (let y = Math.floor(y0 + r * ch); y < y0 + (r + 1) * ch; y++) for (let x = Math.floor(x0 + q * cw); x < x0 + (q + 1) * cw; x++, n++)
      sum += y < c.height ? px[(y * c.width + x) * 4 + 3] : 0;
    cov.push(sum / n / 255);
  }
  const lvl = v => Math.min(RAMP.length - 1, Math.round(v * (RAMP.length - 1)));
  const born = cov.map((v, i) => 200 + (i % W) / W * 900 + Math.random() * 400);
  const glitch = new Map();
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const esc = ch => ch === "<" ? "&lt;" : ch === ">" ? "&gt;" : ch === "&" ? "&amp;" : ch;
  let t0;
  const frame = now => {
    t0 ??= now;
    const t = reduce ? 1e9 : now - t0, sweep = ((t - 2500) % 7000) / 7000 * (W + H + 20) - 10;
    if (!reduce && t > 1500 && Math.random() < .08) glitch.set(Math.floor(Math.random() * cov.length), now + 60 + Math.random() * 80);
    let out = "", run = "", cls = null;
    for (let i = 0; i < cov.length; i++) {
      const q = i % W, r = (i - q) / W, v = cov[i];
      let k = lvl(v), chr, cl;
      if (k === 0) { chr = " "; cl = ""; }
      else if (t < born[i] - 350) { chr = " "; cl = ""; }
      else if (t < born[i] || glitch.get(i) > now) { chr = NOISE[(i * 31 + (now / 70 | 0) * 17) % NOISE.length]; cl = "n"; }
      else {
        const d = Math.abs(q + r * 1.6 - sweep);
        if (t > 2500 && d < 2.5) { k = Math.min(RAMP.length - 1, k + 1); cl = "s"; }
        else cl = k < 2 ? "m" : "h";
        chr = RAMP[k];
      }
      if (cl !== cls) { out += cls ? `<span class="${cls}">${run}</span>` : run; run = ""; cls = cl; }
      run += esc(chr);
      if (q === W - 1) { out += cls ? `<span class="${cls}">${run}</span>` : run; out += r < H - 1 ? "\n" : ""; run = ""; cls = null; }
    }
    pre.innerHTML = out;
    if (!reduce) requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
})();
