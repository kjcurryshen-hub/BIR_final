// 聊天問答 page. With the full version (py app.py) every message goes to POST /api/chat; in the preview mode
// (py app.py --preview, BIR_Final_Chat.html) ChatEngine (chat-engine.js) answers in the browser.
const $ = (id) => document.getElementById(id);
const DATA = JSON.parse($("chat-data").textContent);
const { recipes, engine } = DATA;
const links = DATA.links || { home: "./" };
const STORE_KEY = "bir-chat-v1";
const MAX_CONVERSATIONS = 20;
const MAX_TURNS = 60;
const MAX_PHOTO_BYTES = 15 * 1024 * 1024;
const EXAMPLES = [
  { text: "上傳一張照片問這是什麼", note: "照片辨識：Top-5 候選與熱量", photo: true },
  { text: "雞肉、白飯、醬油", note: "用食材找料理" },
  { text: "兩人、海鮮、30 分鐘內", note: "用條件找料理" },
  { text: "冰箱有雞肉和高麗菜，熱量不要太高", note: "冰箱推薦" },
];

const thread = $("chat-thread");
const input = $("chat-input");
const form = $("chat-form");
const photoInput = $("chat-photo");
const state = { store: { conversations: [], current: null }, photo: null, busy: false };

function escapeHtml(value) {
  const chars = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
  return String(value ?? "").replace(/[&<>"']/g, (match) => chars[match]);
}

// ---------- storage (localStorage can be blocked or full: always keep working in memory) ----------

function loadStore() {
  try {
    const stored = JSON.parse(localStorage.getItem(STORE_KEY) || "null");
    if (stored && Array.isArray(stored.conversations)) return stored;
  } catch { /* private mode, file:// or a broken value */ }
  return { conversations: [], current: null };
}

function saveStore() {
  const { store } = state;
  store.conversations = store.conversations.slice(0, MAX_CONVERSATIONS);
  for (let attempt = 0; attempt < 3; attempt += 1) {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify(store));
      return;
    } catch {
      // Full: drop the oldest conversation (never the open one) and try again.
      const index = store.conversations.findLastIndex((item) => item.id !== store.current);
      if (index < 0) return;
      store.conversations.splice(index, 1);
    }
  }
}

function currentConversation() {
  return state.store.conversations.find(({ id }) => id === state.store.current) || null;
}

function newConversation() {
  const conversation = { id: `c${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`, title: "新對話", updated: Date.now(), turns: [], context: {} };
  state.store.conversations.unshift(conversation);
  state.store.current = conversation.id;
  return conversation;
}

// ---------- rendering ----------

function replyHtml(answer) {
  let html = escapeHtml(answer.reply).replace(/&lt;b&gt;/g, "<b>").replace(/&lt;\/b&gt;/g, "</b>");
  const chips = (answer.interpreted || []).map((label) => `<span class="chat-chip">${escapeHtml(label)}</span>`).join("");
  return html.replace("{條件}", chips);
}

function photoHtml(card) {
  if (!card.image) return `<span class="no-photo" aria-hidden="true">${escapeHtml(card.title.slice(0, 1))}</span>`;
  const credit = card.photo && card.photo.source_type === "dataset"
    ? `<span class="photo-credit">照片來源：${escapeHtml(card.photo.dataset)}（學術使用）</span>` : "";
  return `<img src="${escapeHtml(card.image)}" alt="" loading="lazy">${credit}`;
}

function recipeLink(id) {
  return `${links.home}#recipe=${encodeURIComponent(id)}`;
}

function dishCardHtml(card) {
  const next = card.portion === "large" ? "改成中份" : "改成大份";
  return `<article class="dish-card">
    <div class="card-image">${photoHtml(card)}</div>
    <div class="dish-info">
      <h3>${escapeHtml(card.title)}</h3>
      <p class="dish-meta">${escapeHtml(card.portion_label)}${card.grams ? `（約 ${card.grams} g）` : ""} · ${card.minutes} 分鐘</p>
      <p class="dish-kcal">${card.kcal} <small>kcal</small></p>
      <ul class="macros">
        <li class="protein">蛋白質 <b>${card.protein}</b> g</li>
        <li class="fat">脂肪 <b>${card.fat}</b> g</li>
        <li class="carbs">碳水 <b>${card.carbs}</b> g</li>
      </ul>
      <div class="card-actions">
        <a class="action-primary" href="${escapeHtml(recipeLink(card.id))}" target="_blank" rel="noopener">看食譜</a>
        <button type="button" class="action-outline" data-send="${next}">${next}</button>
        <button type="button" class="action-outline" data-send="為什麼是這道？">為什麼是這道？</button>
      </div>
    </div>
  </article>`;
}

function smallCardsHtml(cards) {
  return `<div class="small-cards">${cards.map((card, index) => `
    <button type="button" class="small-card" data-send="第${index + 1}個呢" title="看${escapeHtml(card.title)}">
      <span class="card-image">${photoHtml(card)}</span>
      <span class="small-body">
        <span class="small-title">${escapeHtml(card.title)}</span>
        <span class="kcal">${card.kcal} kcal · ${card.minutes} 分鐘${typeof card.similarity === "number" ? ` · 照片相似度 ${card.similarity.toFixed(2)}` : ""}</span>
        ${card.have ? `<span class="have"><b>已有：</b>${escapeHtml(card.have.join("、") || "—")}</span>` : ""}
        ${card.have ? `<span class="missing"><b>還缺：</b>${escapeHtml(card.missing.join("、") || "都有了")}</span>` : ""}
        ${card.matched ? `<span class="have"><b>命中食材：</b>${escapeHtml(card.matched.join("、"))}</span>` : ""}
      </span>
    </button>`).join("")}</div>`;
}

function recipeCardHtml(card) {
  const rows = card.ingredients.map(({ name, grams }) => `<tr><th scope="row">${escapeHtml(name)}</th><td>${grams} g</td></tr>`).join("");
  const steps = card.steps ? `<ol>${card.steps.map((step) => `<li>${escapeHtml(step)}</li>`).join("")}</ol>` : "";
  return `<section class="chat-recipe">
    <h4>${escapeHtml(card.title)}・${card.people} 人份食材</h4>
    <table><tbody>${rows}</tbody></table>
    ${steps ? `<h4>步驟（約 ${card.minutes} 分鐘）</h4>${steps}` : ""}
    <div class="card-actions"><a class="action-primary" href="${escapeHtml(recipeLink(card.id))}" target="_blank" rel="noopener">看食譜</a></div>
  </section>`;
}

function mapCardHtml(card) {
  if (!String(card.url).startsWith("https://www.google.com/maps/")) return "";
  return `<a class="map-card" href="${escapeHtml(card.url)}" target="_blank" rel="noopener noreferrer"><span class="map-pin" aria-hidden="true"></span>${escapeHtml(card.label)}</a>`;
}

function cardsHtml(cards = []) {
  const small = cards.filter(({ type }) => type === "small");
  return cards.filter(({ type }) => type !== "small").map((card) => {
    if (card.type === "dish") return dishCardHtml(card);
    if (card.type === "recipe") return recipeCardHtml(card);
    if (card.type === "map") return mapCardHtml(card);
    return "";
  }).join("") + (small.length ? smallCardsHtml(small) : "");
}

function avatar() {
  return '<span class="brand-mark bot-avatar" aria-hidden="true"><i></i></span>';
}

function turnHtml(turn) {
  if (turn.role === "user") {
    return `<div class="msg-user">
      ${turn.thumb ? `<div class="user-photo"><img src="${escapeHtml(turn.thumb)}" alt="附上的照片"></div>` : ""}
      ${turn.text ? `<div class="bubble">${escapeHtml(turn.text)}</div>` : ""}
    </div>`;
  }
  return `<div class="msg-bot">${avatar()}<div class="bot-content">
    <p class="bot-text">${replyHtml(turn.answer)}</p>${cardsHtml(turn.answer.cards)}</div></div>`;
}

function welcomeHtml() {
  return `<div class="msg-bot">${avatar()}<div class="bot-content welcome">
    <h2>想吃什麼？問我就好</h2>
    <p>可以上傳一張料理照片問這是什麼，也可以列出食材、人數、時間或熱量條件。回答只根據資料庫裡的 ${recipes.length} 道食譜和食藥署營養資料。</p>
    <div class="examples">${EXAMPLES.map((example, index) => `<button type="button" data-example="${index}">${escapeHtml(example.text)}<small>${escapeHtml(example.note)}</small></button>`).join("")}</div>
  </div></div>`;
}

function renderThread(typing = false) {
  const conversation = currentConversation();
  const turns = conversation ? conversation.turns : [];
  thread.innerHTML = (turns.length ? turns.map(turnHtml).join("") : welcomeHtml())
    + (typing ? `<div class="msg-bot">${avatar()}<div class="bot-content"><span class="typing" aria-label="回覆中"><i></i><i></i><i></i></span></div></div>` : "");
  $("chat-title").textContent = conversation && conversation.turns.length ? conversation.title : "聊天問答";
  const last = [...turns].reverse().find(({ role }) => role === "bot");
  $("suggestions").innerHTML = (last && !typing ? last.answer.suggestions || [] : []).slice(0, 4)
    .map((text) => `<button type="button" data-send="${escapeHtml(text)}">${escapeHtml(text)}</button>`).join("");
  requestAnimationFrame(() => { $("chat-scroll").scrollTop = $("chat-scroll").scrollHeight; });
}

function renderSidebar() {
  const items = [...state.store.conversations].filter(({ turns }) => turns.length).sort((a, b) => b.updated - a.updated);
  $("recent-list").innerHTML = items.map(({ id, title }) => `<li><button type="button" data-conversation="${escapeHtml(id)}"
    aria-current="${id === state.store.current}">${escapeHtml(title)}</button></li>`).join("");
}

function render(typing = false) {
  renderSidebar();
  renderThread(typing);
}

// ---------- photos ----------

function loadImage(source) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => resolve(image);
    image.onerror = () => reject(new Error("照片無法讀取，請換一張 JPG、PNG 或 WebP。"));
    image.src = source;
  });
}

function toDataUrl(image, side, quality) {
  const canvas = document.createElement("canvas");
  const factor = Math.min(1, side / Math.max(image.naturalWidth, image.naturalHeight));
  canvas.width = Math.max(1, Math.round(image.naturalWidth * factor));
  canvas.height = Math.max(1, Math.round(image.naturalHeight * factor));
  const context = canvas.getContext("2d", { alpha: false });
  context.fillStyle = "#fff";
  context.fillRect(0, 0, canvas.width, canvas.height);
  context.drawImage(image, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL("image/jpeg", quality);
}

async function pickPhoto(file) {
  setError();
  if (!file) return;
  if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
    setError("請選擇 JPG、PNG 或 WebP 格式的照片。");
    return;
  }
  if (file.size > MAX_PHOTO_BYTES) {
    setError("照片需小於 15 MB。");
    return;
  }
  const url = URL.createObjectURL(file);
  try {
    const image = await loadImage(url);
    state.photo = { data: toDataUrl(image, 900, 0.9), thumb: toDataUrl(image, 260, 0.72), name: file.name || "貼上的照片" };
    $("photo-chip-img").src = state.photo.thumb;
    $("photo-chip-name").textContent = state.photo.name;
    $("photo-chip").hidden = false;
    input.focus();
  } catch (error) {
    setError(error.message);
  } finally {
    URL.revokeObjectURL(url);
  }
}

function clearPhoto() {
  state.photo = null;
  $("photo-chip").hidden = true;
  $("photo-chip-img").removeAttribute("src");
  photoInput.value = "";
}

// ---------- sending ----------

function setError(message = "") {
  $("chat-error").hidden = !message;
  $("chat-error").textContent = message;
}

async function apiChat(payload) {
  const response = await fetch("./api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const result = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(result.error || "回覆失敗，請再試一次。");
  return result;
}

async function send(text) {
  text = (text || "").trim();
  const photo = state.photo;
  if (state.busy || (!text && !photo)) return;
  setError();
  state.busy = true;
  $("send-button").disabled = true;
  const conversation = currentConversation() || newConversation();
  conversation.turns.push({ role: "user", text, thumb: photo ? photo.thumb : null });
  if (conversation.turns.length === 1) conversation.title = (text || "照片辨識").slice(0, 24);
  input.value = "";
  resizeInput();
  clearPhoto();
  render(true);
  let answer;
  try {
    answer = engine === "clip"
      ? await apiChat({ message: text, photo: photo ? photo.data : null, context: conversation.context })
      : await ChatEngine.respond(text, photo ? photo.data : null, conversation.context, recipes);
  } catch (error) {
    answer = { intent: "error", interpreted: [], reply: error.message || "回覆失敗，請再試一次。", cards: [], suggestions: [], context: conversation.context };
  }
  conversation.turns.push({ role: "bot", answer });
  conversation.turns = conversation.turns.slice(-MAX_TURNS);
  conversation.context = answer.context || {};
  conversation.updated = Date.now();
  state.busy = false;
  $("send-button").disabled = false;
  saveStore();
  render();
  input.focus();
}

function resizeInput() {
  input.style.height = "auto";
  input.style.height = `${Math.min(input.scrollHeight, 160)}px`;
}

// ---------- wiring ----------

function setupTheme() {
  try {
    if (localStorage.getItem("bir-theme") === "night") document.documentElement.dataset.theme = "night";
  } catch { /* ignore */ }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  void send(input.value);
});
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    void send(input.value);
  }
});
input.addEventListener("input", resizeInput);
$("attach-button").addEventListener("click", () => photoInput.click());
photoInput.addEventListener("change", () => { void pickPhoto(photoInput.files[0]); });
$("photo-remove").addEventListener("click", clearPhoto);
$("new-chat").addEventListener("click", () => {
  const empty = state.store.conversations.find(({ turns }) => !turns.length);
  state.store.current = (empty || newConversation()).id;
  saveStore();
  render();
  closeSidebar();
  input.focus();
});
$("recent-list").addEventListener("click", (event) => {
  const button = event.target.closest("[data-conversation]");
  if (!button) return;
  state.store.current = button.dataset.conversation;
  saveStore();
  render();
  closeSidebar();
});
document.addEventListener("click", (event) => {
  const action = event.target.closest("[data-send]");
  if (action) {
    void send(action.dataset.send);
    return;
  }
  const example = event.target.closest("[data-example]");
  if (example) {
    const item = EXAMPLES[Number(example.dataset.example)];
    if (item.photo) {
      input.value = "這是什麼？熱量多少？";
      resizeInput();
      photoInput.click();
    } else {
      void send(item.text);
    }
  }
});

let dragDepth = 0;
window.addEventListener("dragenter", (event) => {
  if (![...(event.dataTransfer?.types || [])].includes("Files")) return;
  dragDepth += 1;
  $("drop-overlay").hidden = false;
});
window.addEventListener("dragleave", () => {
  dragDepth = Math.max(0, dragDepth - 1);
  if (!dragDepth) $("drop-overlay").hidden = true;
});
window.addEventListener("dragover", (event) => event.preventDefault());
window.addEventListener("drop", (event) => {
  event.preventDefault();
  dragDepth = 0;
  $("drop-overlay").hidden = true;
  void pickPhoto(event.dataTransfer?.files?.[0]);
});
document.addEventListener("paste", (event) => {
  const file = [...(event.clipboardData?.files || [])].find((item) => item.type.startsWith("image/"));
  if (!file) return;
  event.preventDefault();
  void pickPhoto(file);
});

function closeSidebar() {
  $("chat-sidebar").classList.remove("is-open");
  $("menu-button").setAttribute("aria-expanded", "false");
}
$("menu-button").addEventListener("click", () => {
  const open = $("chat-sidebar").classList.toggle("is-open");
  $("menu-button").setAttribute("aria-expanded", String(open));
});

$("home-link").href = links.home;
$("engine-note").textContent = engine === "clip" ? "完整版：可辨識照片" : "預覽模式：照片辨識需要完整版";
setupTheme();
state.store = loadStore();
if (!currentConversation()) {
  const empty = state.store.conversations.find(({ turns }) => !turns.length);
  state.store.current = empty ? empty.id : null;
}
render();
