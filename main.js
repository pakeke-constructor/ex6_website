const io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? e.target.play() : e.target.pause()));
document.querySelectorAll("video").forEach(v => io.observe(v));
document.querySelectorAll("[data-copy]").forEach(b => b.onclick = () => {
  navigator.clipboard.writeText(b.dataset.copy);
  b.textContent = "[copied]";
  setTimeout(() => b.textContent = "[copy]", 1500);
});
const ctx = document.getElementById("ctx");
const CTX = {};
const openCtx = b => {
  document.getElementById("ctx-title").textContent = `${b.dataset.name} context window · ${b.dataset.tokens}`;
  document.getElementById("ctx-text").replaceChildren(...CTX[b.dataset.ctx].map(m => {
    const box = document.createElement("div"), title = document.createElement("span"), text = document.createElement("pre");
    box.className = `msg ${m.role}`;
    title.className = "title";
    title.textContent = m.name ? `${m.role}: ${m.name}` : m.role;
    text.textContent = m.text;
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
