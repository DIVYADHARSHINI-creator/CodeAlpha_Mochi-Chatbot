const $ = (s) => document.querySelector(s);
const log = $("#log"), input = $("#input"), sendBtn = $("#send");
const STARTERS = ["Solve 24 × 18", "Explain photosynthesis", "What caused World War II?", "Where is my order?"];
const SAY = {
  idle: "Mew! Ask me anything.", happy: "Purr-fect, found it!",
  thinking: "Hmm, let me look…", confused: "Hmm, that's a tricky one.",
};
let busy = false, lastQuestion = "";

function setMood(mood, text) {
  const hero = $("#heroCat");
  hero.innerHTML = catSVG(mood);
  hero.classList.toggle("react", mood !== "idle");
  $("#heroSay").textContent = text || SAY[mood] || SAY.idle;
  $("#topCat").innerHTML = catSVG(mood === "thinking" ? "thinking" : "idle");
  $("#status").textContent = mood === "thinking" ? "Looking through the help center…" : "Online · replies instantly";
}

const esc = (s) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
function inline(s) { return esc(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>"); }
function md(text) {
  const out = []; let list = null;
  const close = () => { if (list) { out.push(`</${list}>`); list = null; } };
  for (const line of text.split("\n")) {
    let m;
    if ((m = line.match(/^- (.*)/))) { if (list !== "ul") { close(); out.push("<ul>"); list = "ul"; } out.push(`<li>${inline(m[1])}</li>`); }
    else if ((m = line.match(/^\d+\. (.*)/))) { if (list !== "ol") { close(); out.push("<ol>"); list = "ol"; } out.push(`<li>${inline(m[1])}</li>`); }
    else if (line.trim()) { close(); out.push(`<p>${inline(line)}</p>`); }
  }
  close();
  return out.join("");
}

function scrollDown() { log.scrollTop = log.scrollHeight; }

function addUser(text) {
  const row = document.createElement("div");
  row.className = "row user";
  row.innerHTML = `<div class="bubble">${esc(text)}</div>`;
  log.appendChild(row); scrollDown();
}

function addBot(html, mood = "happy") {
  const row = document.createElement("div");
  row.className = "row bot";
  row.innerHTML = `<div class="avatar">${catSVG(mood === "happy" ? "happy" : mood)}</div><div class="bubble">${html}</div>`;
  log.appendChild(row); scrollDown();
  return row;
}

function chipsEl(items) {
  const wrap = document.createElement("div");
  wrap.className = "chips";
  items.forEach((it) => {
    const b = document.createElement("button");
    b.className = "chip"; b.type = "button";
    b.textContent = it.question;
    b.addEventListener("click", () => ask(it.question, it.id));
    wrap.appendChild(b);
  });
  return wrap;
}

function renderReply(r, question) {
  const row = addBot(md(r.answer), r.mood);
  const bubble = row.querySelector(".bubble");
  if (r.type === "answer") {
    const meta = document.createElement("div");
    meta.className = "meta";
    meta.innerHTML = `<span class="tag">${esc(r.category)}</span>
      <span class="fb"><button type="button" data-v="1">Helpful</button><button type="button" data-v="0">Not helpful</button></span>`;
    meta.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
      fetch("/api/feedback", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, faq_id: r.id, helpful: b.dataset.v === "1" }) }).catch(() => {});
      meta.querySelectorAll("button").forEach((x) => (x.disabled = true));
      b.textContent = b.dataset.v === "1" ? "Thanks!" : "Noted, thanks";
    }));
    bubble.appendChild(meta);
    if (r.related && r.related.length) {
      const p = document.createElement("p"); p.style.cssText = "margin:12px 0 0;font-size:13px;color:var(--muted);font-weight:700";
      p.textContent = "You might also ask"; bubble.appendChild(p);
      bubble.appendChild(chipsEl(r.related));
    }
  } else if (r.suggestions && r.suggestions.length) {
    bubble.appendChild(chipsEl(r.suggestions));
  }
  if (r.type === "general") {
    const meta = document.createElement("div");
    meta.className = "meta";
    meta.innerHTML = `<span class="tag">AI knowledge</span>`;
    bubble.appendChild(meta);
  }
  setMood(r.mood || "happy");
  if (r.mood === "happy") setTimeout(() => !busy && setMood("idle"), 3500);
}

async function ask(text, faqId) {
  text = text.trim();
  if (!text || busy) return;
  busy = true; sendBtn.disabled = true; lastQuestion = text;
  $("#starters").hidden = true;
  addUser(text);
  input.value = ""; autosize();
  setMood("thinking");
  const typing = addBot('<div class="typing" aria-label="Mochi is typing"><i></i><i></i><i></i></div>', "idle");
  try {
    const [res] = await Promise.all([
      fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(faqId ? { faq_id: faqId, message: text } : { message: text }) }).then((r) => r.json()),
      new Promise((ok) => setTimeout(ok, 650)),
    ]);
    typing.remove(); busy = false;
    renderReply(res, text);
  } catch (e) {
    typing.remove(); busy = false;
    renderReply({ type: "fallback", mood: "confused", answer: "I can't reach the server right now. Check that `python run.py` is still running, then try again." }, text);
  }
  sendBtn.disabled = false; input.focus();
}

function autosize() { input.style.height = "auto"; input.style.height = Math.min(input.scrollHeight, 120) + "px"; }
input.addEventListener("input", autosize);
input.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); ask(input.value); } });
sendBtn.addEventListener("click", () => ask(input.value));

function welcome() {
  log.innerHTML = "";
  addBot("<p>Hi, I'm <strong>Mochi</strong> — your fluffy AI companion.</p><p>I can help with Whisker Labs, maths, science, history, coding and more.</p>", "happy");
  const s = $("#starters"); s.hidden = false; s.innerHTML = "";
  STARTERS.forEach((q) => { const b = document.createElement("button"); b.className = "chip"; b.type = "button"; b.textContent = q; b.addEventListener("click", () => ask(q)); s.appendChild(b); });
  setMood("idle");
}
$("#clearBtn").addEventListener("click", () => { if (!busy) welcome(); });

fetch("/api/topics").then((r) => r.json()).then((cats) => {
  const nav = $("#topics");
  Object.entries(cats).forEach(([name, items]) => {
    const d = document.createElement("details");
    d.innerHTML = `<summary>${esc(name)}</summary><ul></ul>`;
    items.forEach((it) => {
      const li = document.createElement("li"), b = document.createElement("button");
      b.type = "button"; b.textContent = it.question;
      b.addEventListener("click", () => { $("#side").classList.remove("open"); ask(it.question, it.id); });
      li.appendChild(b); d.querySelector("ul").appendChild(li);
    });
    nav.appendChild(d);
  });
}).catch(() => {});

$("#menuBtn").addEventListener("click", () => {
  const open = $("#side").classList.toggle("open");
  $("#menuBtn").setAttribute("aria-expanded", open);
});
welcome();
