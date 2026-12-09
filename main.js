const io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? e.target.play() : e.target.pause()));
document.querySelectorAll("video").forEach(v => io.observe(v));
const SETUP_URL = "TODO_SETUP_LINK"; // TODO: fill in setup instructions link
const SETUP_PROMPT = `I want to get ex6 (a coding harness) set up. The instructions are at ${SETUP_URL}. Please follow them and get me set up.`;
document.getElementById("setup-prompt").textContent = SETUP_PROMPT;
document.getElementById("setup-copy").dataset.copy = SETUP_PROMPT;
document.querySelectorAll("[data-copy]").forEach(b => b.onclick = () => {
  navigator.clipboard.writeText(b.dataset.copy);
  b.textContent = "[copied]";
  setTimeout(() => b.textContent = "[copy]", 1500);
});
const PY = /(#.*)|("""[\s\S]*?"""|'''[\s\S]*?'''|[rbf]?"(?:\\.|[^"\\\n])*"|[rbf]?'(?:\\.|[^'\\\n])*')|(@[\w.]+)|\b(def|class)(\s+)(\w+)|\b(import|from|as|return|if|elif|else|for|while|in|not|and|or|is|try|except|finally|with|yield|lambda|raise|pass|break|continue|global|del|None|True|False)\b|\b(print|len|str|int|float|bool|list|dict|tuple|set|open|range|enumerate|isinstance|sorted|next|super|self)\b|\b(\d+(?:\.\d+)?)\b/g;
const highlight = src => {
  const out = [];
  let last = 0;
  const span = (cls, s) => { const e = document.createElement("i"); e.className = cls; e.textContent = s; out.push(e); };
  for (const m of src.matchAll(PY)) {
    out.push(src.slice(last, m.index));
    last = m.index + m[0].length;
    if (m[1]) span("c", m[1]);
    else if (m[2]) span("s", m[2]);
    else if (m[3]) span("d", m[3]);
    else if (m[4]) { span("k", m[4]); out.push(m[5]); span("f", m[6]); }
    else if (m[7]) span("k", m[7]);
    else if (m[8]) span("b", m[8]);
    else span("n", m[9]);
  }
  out.push(src.slice(last));
  return out;
};
const ctx = document.getElementById("ctx");
const CTX = {};
const openCtx = b => {
  document.getElementById("ctx-title").textContent = b.dataset.name ? `${b.dataset.name} context window · ${b.dataset.tokens}` : `plugin · ${CTX[b.dataset.ctx][0].name}`;
  document.getElementById("ctx-text").replaceChildren(...CTX[b.dataset.ctx].map(m => {
    const box = document.createElement("div"), title = document.createElement("span"), text = document.createElement("pre");
    box.className = `msg ${m.role}`;
    title.className = "title";
    title.textContent = m.name ? `${m.role}: ${m.name}` : m.role;
    if (m.role === "file") { text.className = "code"; text.append(...highlight(m.text)); }
    else text.textContent = m.text;
    box.append(title, text);
    return box;
  }));
  ctx.hidden = false;
  document.body.style.overflow = "hidden";
};
document.querySelectorAll("[data-ctx]").forEach(b => b.onclick = () => {
  if (CTX[b.dataset.ctx]) return openCtx(b);
  const s = document.createElement("script");
  s.src = `media/${b.dataset.ctx}.js`;
  s.onload = () => openCtx(b);
  document.head.append(s);
});
document.getElementById("show-keys").onclick = () => {
  document.getElementById("ctx-title").textContent = "ex6 keys · press ? in ex6";
  document.getElementById("ctx-text").replaceChildren(document.getElementById("keys").content.cloneNode(true));
  ctx.hidden = false;
  document.body.style.overflow = "hidden";
};
const closeCtx = () => { ctx.hidden = true; document.body.style.overflow = ""; };
document.getElementById("ctx-close").onclick = closeCtx;
ctx.onclick = e => e.target === ctx && closeCtx();
document.addEventListener("keydown", e => e.key === "Escape" && closeCtx());
