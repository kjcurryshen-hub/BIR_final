// 聊天問答 page. With the full version (py app.py) every message goes to POST /api/chat; in the preview mode
// (py app.py --preview, BIR_Final_Chat.html) ChatEngine (chat-engine.js) answers in the browser.
// 找店家 lists only these cities (places.PAGE_REGION).
const SHOP_CITIES = ["嘉義", "台南", "高雄"];
const $ = (id) => document.getElementById(id);
const DATA = JSON.parse($("chat-data").textContent);
const { recipes, engine } = DATA;
const links = DATA.links || { home: "./" };
const STORE_KEY = "bir-chat-v1";
const DAY_KEY = "bir-day-v1";
const MAX_CONVERSATIONS = 20;
const MAX_TURNS = 60;
const MAX_PHOTO_BYTES = 15 * 1024 * 1024;
const EXAMPLES = [
  { text: "上傳這一餐的照片", note: "菜填滿畫面一半以上，旁邊放筷子或湯匙", photo: true },
  { text: "上傳便當的照片", note: "每樣菜分開算，估出總熱量", photo: true, message: "這是便當，分開算每樣菜" },
  { text: "我吃了滷肉飯和兩碗貢丸湯", note: "一次算好幾道" },
  { text: "兩人、海鮮、30 分鐘內", note: "用條件找料理" },
  { text: "冰箱有雞肉和高麗菜，熱量不要太高", note: "冰箱推薦" },
];

const thread = $("chat-thread");
const input = $("chat-input");
const form = $("chat-form");
const photoInput = $("chat-photo");
const recipeById = new Map(recipes.map((recipe) => [recipe.id, recipe]));
// The foods of a bento (data/side_dishes.json): they are only used for the meal.
const sides = DATA.sides || [];
const foodById = new Map([...recipes, ...sides].map((food) => [food.id, food]));
// Foods that are not in the database come with the answer (context.custom), with Gemini's estimate.
function learnFoods() {
  for (const food of currentConversation()?.context?.custom || []) foodById.set(food.id, food);
}

// lastPhoto: the photo of the last message, to look at it again in the other way (one dish or every food).
const state = { store: { conversations: [], current: null }, photo: null, lastPhoto: null, busy: false };
const AGAIN_RE = /^(這是便當，分開算每樣菜|只認一道菜)$/;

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
  if (!card.image) return `<span class="no-photo">${DishArt.svg(card)}<small>示意圖</small></span>`;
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
      <p class="dish-meta">${escapeHtml(card.portion_label)}${card.grams ? `（約 ${card.grams} g${card.without_soup ? "，不含湯水" : ""}）` : ""} · ${card.minutes} 分鐘</p>
      <p class="dish-kcal">${card.kcal} <small>kcal</small></p>
      <ul class="macros">
        <li class="protein">蛋白質 <b>${card.protein}</b> g</li>
        <li class="fat">脂肪 <b>${card.fat}</b> g</li>
        <li class="carbs">碳水 <b>${card.carbs}</b> g</li>
      </ul>
      <div class="card-actions">
        <a class="action-primary" href="${escapeHtml(recipeLink(card.id))}" target="_blank" rel="noopener">看食譜</a>
        <button type="button" class="action-outline" data-send="${next}">${next}</button>
        <button type="button" class="action-outline" data-send="加到這一餐">加到這一餐</button>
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
        <span class="kcal">${card.kcal} kcal · ${card.minutes} 分鐘${typeof card.similarity === "number" ? ` · 相符分數 ${card.similarity.toFixed(2)}` : ""}</span>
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
  const shops = card.dish && SHOP_CITIES.includes(card.city) ? `<a class="action-primary" href="${escapeHtml(links.places || "places.html")}#dish=${encodeURIComponent(card.dish)}&city=${encodeURIComponent(card.city)}">看${escapeHtml(card.city)}的店家清單</a>` : "";
  return `${shops ? `<div class="card-actions">${shops}</div>` : ""}<a class="map-card" href="${escapeHtml(card.url)}" target="_blank" rel="noopener noreferrer"><span class="map-pin" aria-hidden="true"></span>${escapeHtml(card.label)}</a>`;
}

function mealCardHtml(card) {
  return `<section class="meal-card"><table><tbody>${card.items.map((item) => `<tr><th scope="row">${escapeHtml(item.title)}</th>
    <td>${escapeHtml(item.portion_label)} × ${item.count}</td><td>${item.kcal} kcal</td></tr>`).join("")}</tbody></table></section>`;
}

// ---------- the foods of a bento: the photo with an outline for every food, the list and the sum ----------

const PLATE_COLOURS = 8;

function plateCardHtml(card, turn) {
  const editable = turn.answer === plateAnswer();
  const label = (id) => escapeHtml(foodById.get(id)?.title || id);
  const marks = card.foods.map((food, index) => (food.outline || []).map((points) => {
    const middle = [0, 1].map((axis) => points.reduce((sum, point) => sum + point[axis], 0) / points.length / 10);
    return { index, points, middle };
  })).flat();
  const photo = turn.answer.photo && marks.length ? `<div class="plate-photo"><img src="${escapeHtml(turn.answer.photo)}" alt="照片裡認出的菜">
      <svg viewBox="0 0 1000 1000" preserveAspectRatio="none" aria-hidden="true">${marks.map(({ index, points }) =>
        `<polygon class="plate-${index % PLATE_COLOURS}" data-food="${index}" points="${points.map((point) => point.join(",")).join(" ")}"></polygon>`).join("")}</svg>
      ${marks.map(({ index, middle }) => `<b class="plate-${index % PLATE_COLOURS}" style="left:${middle[0].toFixed(1)}%;top:${middle[1].toFixed(1)}%">${index + 1}</b>`).join("")}
    </div>` : "";
  const choices = (food) => {
    const near = [food.id, ...food.others];
    const groups = [...new Set(sides.map(({ group }) => group))];
    return `<optgroup label="看起來像">${near.map((id) => `<option value="${escapeHtml(id)}"${id === food.id ? " selected" : ""}>${label(id)}</option>`).join("")}</optgroup>
      ${groups.map((group) => `<optgroup label="${escapeHtml(group)}">${sides.filter((side) => side.group === group && !near.includes(side.id))
        .map((side) => `<option value="${escapeHtml(side.id)}">${escapeHtml(side.title)}</option>`).join("")}</optgroup>`).join("")}`;
  };
  const rows = card.foods.map((food, index) => `<li data-row="${index}">
      <b class="plate-number plate-${index % PLATE_COLOURS}">${index + 1}</b>
      ${editable ? `<select data-plate="id" data-index="${index}" aria-label="第 ${index + 1} 樣是什麼菜">${choices(food)}</select>` : `<span class="plate-title">${escapeHtml(food.title)}</span>`}
      <strong>${food.kcal} <small>kcal</small></strong>
      <div class="plate-edit">
        ${editable ? `<select data-plate="portion" data-index="${index}" aria-label="${escapeHtml(food.title)}的份量">${Object.entries(ChatEngine.PORTIONS).map(([key, [text]]) =>
          `<option value="${key}"${key === food.portion ? " selected" : ""}>${text}</option>`).join("")}</select>` : `<span>${escapeHtml(food.portion_label)}</span>`}
        <span>${food.grams ? `約 ${food.grams} g` : ""}${food.count !== 1 ? ` · ${food.count} 份` : ""}</span>
        ${foodById.get(food.id)?.source === "Gemini 估計" ? '<span class="plate-estimate">Gemini 估計</span>' : ""}
        ${food.sure ? "" : `<span class="plate-unsure">${food.hidden ? "照片沒拍到" : "不太確定"}</span>`}
        ${editable ? `<button type="button" data-plate-remove="${index}">刪除</button>` : ""}
      </div>
    </li>`).join("");
  const { total } = card;
  return `<section class="plate-card">${photo}<div class="plate-list">
      <ol>${rows}</ol>
      ${editable ? `<label class="plate-more">漏掉的菜 <select data-plate-more aria-label="加上漏掉的菜"><option value="">選一樣加進來</option>${sides
        .filter(({ id }) => !card.foods.some((food) => food.id === id)).map((side) => `<option value="${escapeHtml(side.id)}">${escapeHtml(side.title)}</option>`).join("")}</select></label>` : ""}
      <p class="plate-total"><span>合計（估算）</span><strong>${total.kcal}</strong> kcal</p>
      <ul class="macros"><li class="protein">蛋白質 <b>${total.protein}</b> g</li><li class="fat">脂肪 <b>${total.fat}</b> g</li><li class="carbs">碳水 <b>${total.carbs}</b> g</li></ul>
      ${editable ? '<div class="card-actions"><button type="button" class="action-primary" data-send="加到這一餐">全部加到這一餐</button></div>' : ""}
    </div></section>`;
}

// The last answer, while its foods can still be changed (they are not in the meal yet).
function plateAnswer() {
  const conversation = currentConversation();
  const last = conversation?.turns[conversation.turns.length - 1];
  return last?.role === "bot" && conversation.context?.plate && (last.answer.cards || []).some(({ type }) => type === "plate") ? last.answer : null;
}

// 「沒有滷蛋」 typed after a bento photo: the new list keeps the photo and the outlines of the foods it still has.
function keepOutlines(before, answer) {
  const find = (cards) => (cards || []).find(({ type }) => type === "plate");
  const [old, card] = [find(before.cards), find(answer.cards)];
  if (!old || !card) return;
  answer.photo = before.photo;
  card.foods.forEach((food, index) => {
    const same = old.foods.find(({ id }) => id === food.id) || (old.foods.length === card.foods.length ? old.foods[index] : null);
    if (same) Object.assign(food, { outline: same.outline, others: same.others.filter((id) => id !== food.id), hidden: same.hidden });
  });
}

// change(foods): the foods of the card; the numbers are worked out again from the food data.
function editPlate(change) {
  const answer = plateAnswer();
  if (!answer || state.busy) return;
  const conversation = currentConversation();
  const card = answer.cards.find(({ type }) => type === "plate");
  const foods = change(card.foods.map((food) => ({ ...food })));
  const items = foods.map(({ id, portion, count }) => ({ id, portion, count }));
  const sum = ChatEngine.mealCard(items, foodById);
  card.foods = foods.map((food, index) => {
    const { title, portion_label, kcal, protein, fat, carbs } = sum.items[index];
    const grams = foodById.get(food.id).grams;
    return { ...food, title, portion_label, kcal, protein, fat, carbs,
      grams: grams ? Math.round(grams * ChatEngine.PORTIONS[food.portion][1] * food.count) : food.grams };
  });
  Object.assign(card, { total: sum.total, daily: sum.daily });
  conversation.context = { ...conversation.context, plate: items };
  answer.context = conversation.context;
  answer.reply = `你改過這份清單：${card.foods.map(({ title }) => `<b>${title}</b>`).join("、") || "沒有東西了"}。合計約 <b>${sum.total.kcal} kcal</b>，蛋白質 ${sum.total.protein} g、脂肪 ${sum.total.fat} g、碳水 ${sum.total.carbs} g，約是每日參考值的 ${sum.daily.kcal}% 熱量。`;
  answer.suggestions = foods.length ? ["加到這一餐"] : [];
  saveStore();
  const scroll = $("chat-scroll").scrollTop;
  renderThread();
  requestAnimationFrame(() => { $("chat-scroll").scrollTop = scroll; });
}

thread.addEventListener("change", (event) => {
  const { plate, index } = event.target.dataset;
  if (plate === "id") {
    editPlate((foods) => {
      const old = foods[index].id;
      foods[index] = { ...foods[index], id: event.target.value, sure: true, others: [old, ...foods[index].others.filter((id) => id !== event.target.value)] };
      return foods;
    });
  } else if (plate === "portion") {
    editPlate((foods) => { foods[index].portion = event.target.value; return foods; });
  } else if (event.target.dataset.plateMore !== undefined && event.target.value) {
    editPlate((foods) => [...foods, { id: event.target.value, portion: "medium", count: 1, outline: [], others: [], sure: true }]);
  }
});
thread.addEventListener("click", (event) => {
  const { plateRemove } = event.target.dataset;
  if (plateRemove !== undefined) editPlate((foods) => foods.filter((food, index) => index !== Number(plateRemove)));
});
// Pointing at a row shows its region, and the other way round.
thread.addEventListener("pointerover", (event) => {
  const card = event.target.closest(".plate-card");
  const index = event.target.dataset.food ?? event.target.closest("[data-row]")?.dataset.row;
  card?.querySelectorAll("[data-food], [data-row]").forEach((item) => {
    item.classList.toggle("is-marked", index !== undefined && (item.dataset.food ?? item.dataset.row) === index);
  });
});

function cardsHtml(turn) {
  const cards = turn.answer.cards || [];
  const small = cards.filter(({ type }) => type === "small");
  return cards.filter(({ type }) => type !== "small").map((card) => {
    if (card.type === "dish") return dishCardHtml(card);
    if (card.type === "plate") return plateCardHtml(card, turn);
    if (card.type === "recipe") return recipeCardHtml(card);
    if (card.type === "map") return mapCardHtml(card);
    if (card.type === "meal") return mealCardHtml(card);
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
    <p class="bot-text">${replyHtml(turn.answer)}</p>${viewHtml(turn)}${cardsHtml(turn)}</div></div>`;
}

// Whether the food was large enough on the photo, and what its size was compared with (view: chat.photo_view).
function viewHtml(turn) {
  const { view } = turn.answer;
  if (!view) return "";
  const conversation = currentConversation();
  const last = conversation?.turns[conversation.turns.length - 1] === turn;
  const zoom = view.small && last && !(turn.answer.cards || []).some(({ type }) => type === "meal") && state.lastPhoto?.image && state.lastPhoto.conversation === conversation.id;
  const size = view.reference ? `份量是和照片裡的${escapeHtml(view.reference)}比大小估的。`
    : view.by ? "照片裡沒有筷子或湯匙可以比大小，份量比較不準。" : "";
  return view.small ? `<div class="photo-note is-small"><p><b>菜拍得太小了</b>，只占照片約 ${Math.max(1, Math.round(view.share * 100))}%，菜名和份量都可能不準。請靠近一點重拍，讓菜填滿畫面一半以上。${size}</p>
      ${zoom ? '<button type="button" class="action-outline" data-zoom>放大這張再認一次</button>' : ""}</div>`
    : size ? `<p class="photo-note">${size}</p>` : "";
}

function welcomeHtml() {
  return `<div class="msg-bot">${avatar()}<div class="bot-content welcome">
    <h2>這一餐吃了什麼？</h2>
    <p>拍一張照片，或直接打菜名，我會把每一道的熱量、蛋白質、脂肪和碳水加起來。便當和餐盤會把每樣菜分開算。${DATA.gemini ? "照片會傳給 Google 的 Gemini 辨識，請不要上傳拍到臉或個人資料的照片。" : ""}拍照時讓菜填滿畫面一半以上，旁邊放一雙筷子或湯匙，份量會估得比較準。數字是店家一份的估算，根據圖鑑裡 ${recipes.length} 道食譜和食藥署營養資料。</p>
    <div class="examples">${EXAMPLES.map((example, index) => `<button type="button" data-example="${index}">${escapeHtml(example.text)}<small>${escapeHtml(example.note)}</small></button>`).join("")}</div>
  </div></div>`;
}

// Cutting a photo into its foods takes a while: say so.
const BUSY_TEXT = DATA.gemini ? "正在看照片裡有哪些菜、各有多少" : "正在看照片；如果有好幾樣菜會一樣一樣切開來認，大約需要半分鐘";

function renderThread(typing = false) {
  const conversation = currentConversation();
  const turns = conversation ? conversation.turns : [];
  thread.innerHTML = (turns.length ? turns.map(turnHtml).join("") : welcomeHtml())
    + (typing ? `<div class="msg-bot">${avatar()}<div class="bot-content"><span class="typing" aria-label="回覆中"><i></i><i></i><i></i></span>${
      engine === "clip" && turns[turns.length - 1]?.thumb ? `<span class="typing-note">${BUSY_TEXT}</span>` : ""}</div></div>` : "");
  $("chat-title").textContent = conversation && conversation.turns.length ? conversation.title : "算這一餐";
  const last = [...turns].reverse().find(({ role }) => role === "bot");
  $("suggestions").innerHTML = (last && !typing ? last.answer.suggestions || [] : []).slice(0, 4)
    .map((text) => `<button type="button" data-send="${escapeHtml(text)}">${escapeHtml(text)}</button>`).join("");
  requestAnimationFrame(() => {
    // The end of the conversation, but never past the start of the last answer (a bento can be longer than the window).
    const area = $("chat-scroll");
    const answer = thread.lastElementChild;
    area.scrollTop = answer && answer.offsetHeight > area.clientHeight ? answer.offsetTop - thread.offsetTop : area.scrollHeight;
  });
}

function renderSidebar() {
  const items = [...state.store.conversations].filter(({ turns }) => turns.length).sort((a, b) => b.updated - a.updated);
  $("recent-list").innerHTML = items.map(({ id, title }) => `<li><button type="button" data-conversation="${escapeHtml(id)}"
    aria-current="${id === state.store.current}">${escapeHtml(title)}</button></li>`).join("");
}

// ---------- the order slip: the meal of the open conversation ----------

const mealOf = () => currentConversation()?.context?.meal || [];

// A dish links to its recipe; a food of a bento to the recipe it belongs to, if there is one.
function slipName({ id, title }) {
  const recipe = recipeById.has(id) ? id : foodById.get(id).recipe_id;
  return recipe ? `<a href="${escapeHtml(recipeLink(recipe))}" target="_blank" rel="noopener">${escapeHtml(title)}</a>` : `<span class="slip-name">${escapeHtml(title)}</span>`;
}

// ---------- today: the meals that were noted down (day.js) ----------

function loadDays() {
  try {
    return DayLog.clean(JSON.parse(localStorage.getItem(DAY_KEY) || "null"));
  } catch {
    return DayLog.clean(null);
  }
}

// day: the shown day, null for today (the page can stay open over midnight).
const daily = { log: loadDays(), day: null };

function saveDays(log) {
  daily.log = log;
  try {
    localStorage.setItem(DAY_KEY, JSON.stringify(log));
  } catch { /* blocked or full: the record lasts until the page is closed */ }
  renderDay();
}

// The page is open in another tab too: show what was noted there.
window.addEventListener("storage", (event) => {
  if (event.key !== DAY_KEY) return;
  daily.log = loadDays();
  renderDay();
});

function showTab(tab) {
  for (const [name, body] of [["meal", "slip-body"], ["day", "day-body"]]) {
    $(`tab-${name}`).setAttribute("aria-selected", String(name === tab));
    $(body).hidden = name !== tab;
  }
}

function recordHtml() {
  const now = DayLog.slotOf(new Date());
  return `<div class="slip-record"><label for="record-slot">這是</label><select id="record-slot">${Object.entries(DayLog.SLOTS).map(([slot, label]) =>
    `<option value="${slot}"${slot === now ? " selected" : ""}>${label}</option>`).join("")}</select>
    <button type="button" class="action-primary" data-record>記到今天</button></div>`;
}

function renderDay() {
  const today = DayLog.dateKey(new Date());
  const key = daily.day || today;
  const { log } = daily;
  const { total, left, share, slots, count } = DayLog.summary(log, key);
  const name = key === today ? "今天" : `${Number(key.slice(5, 7))}/${Number(key.slice(8))}`;
  const tip = key === today && count ? DayLog.suggest(log, key, new Date(), recipes) : null;
  const round = 2 * Math.PI * 52;
  const rows = slots.filter(({ slot, foods }) => foods.length || slot !== "snack").map(({ slot, label, foods, kcal }) => `<li>
      <span class="day-slot"><b>${label}</b><span>${foods.length ? `${Math.round(kcal)} kcal` : key === today ? "還沒記" : "沒有記錄"}</span></span>
      <span class="slip-bar"><i style="width:${Math.min(100, 100 * kcal / log.goal)}%"></i></span>
      ${foods.map((food) => `<span class="day-food">${escapeHtml(food.title)}${food.count !== 1 ? ` × ${food.count}` : ""}${food.portion_label && food.portion_label !== "中份" ? `（${escapeHtml(food.portion_label)}）` : ""}
        <button type="button" data-day-remove="${food.index}" aria-label="刪除${escapeHtml(food.title)}">刪除</button></span>`).join("")}
      ${tip && tip.slot === slot ? `<span class="day-tip">可以吃 <a href="${escapeHtml(recipeLink(tip.id))}" target="_blank" rel="noopener">${escapeHtml(tip.title)}</a>，${tip.kcal} kcal，不會超過目標</span>` : ""}
    </li>`).join("");
  const days = DayLog.week(log, today);
  const top = Math.max(log.goal, ...days.map(({ kcal }) => kcal)) * 1.05;
  const chart = days.map(({ day, kcal, known }) => `<button type="button" data-day="${day}" aria-pressed="${day === key}"
      aria-label="${Number(day.slice(5, 7))} 月 ${Number(day.slice(8))} 日，${known ? `${Math.round(kcal)} kcal` : "沒有記錄"}">
      <span class="day-value">${known ? Math.round(kcal) : ""}</span><span class="day-column"><i style="height:${100 * kcal / top}%"></i></span>
      <span class="day-date">${day === today ? "今天" : `${Number(day.slice(5, 7))}/${Number(day.slice(8))}`}</span></button>`).join("");
  $("day-body").innerHTML = `<div class="day-ring${left < 0 ? " is-over" : ""}">
      <svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52"></circle><circle class="day-eaten" cx="60" cy="60" r="52" stroke-dasharray="${Math.min(1, share) * round} ${round}"></circle></svg>
      <p><span>${left < 0 ? "超過目標" : key === today ? "還可以吃" : "離目標還有"}</span><strong>${Math.abs(left)}</strong><span>kcal</span></p>
    </div>
    <p class="day-goal">${name === "今天" ? name : `${name} `}已吃 <b>${Math.round(total.kcal)}</b>，目標 <input type="number" id="day-goal" value="${log.goal}" min="${DayLog.GOAL_RANGE[0]}" max="${DayLog.GOAL_RANGE[1]}" step="50" aria-label="每天的熱量目標"> kcal</p>
    <ul class="macros day-macros"><li class="protein">蛋白質 <b>${total.protein}</b> g</li><li class="fat">脂肪 <b>${total.fat}</b> g</li><li class="carbs">碳水 <b>${total.carbs}</b> g</li></ul>
    ${count ? "" : `<p class="slip-empty">${name}還沒有記錄。${key === today ? "在「這一餐」加好菜，再按「記到今天」。" : ""}</p>`}
    <ul class="day-slots">${rows}</ul>
    <h3 class="day-week-title">最近 7 天</h3>
    <div class="day-week"><span class="day-line" style="--goal:${log.goal / top}"></span>${chart}</div>
    <p class="slip-note">虛線是每天的目標。2000 kcal 是成人營養標示的參考值，每個人需要的不一樣，可以自己改。記錄只存在這個瀏覽器。</p>`;
}

$("tab-meal").addEventListener("click", () => showTab("meal"));
$("tab-day").addEventListener("click", () => { daily.day = null; renderDay(); showTab("day"); });
$("day-body").addEventListener("change", (event) => {
  if (event.target.id === "day-goal") saveDays({ ...daily.log, goal: DayLog.goalOf(event.target.value) });
});
$("day-body").addEventListener("click", (event) => {
  const day = event.target.closest("[data-day]")?.dataset.day;
  const { dayRemove } = event.target.dataset;
  if (day) {
    daily.day = day === DayLog.dateKey(new Date()) ? null : day;
    renderDay();
  } else if (dayRemove !== undefined) {
    saveDays(DayLog.remove(daily.log, daily.day || DayLog.dateKey(new Date()), Number(dayRemove)));
  }
});

// The meal goes to today and is empty again, so the next one starts from nothing and nothing is counted twice.
function recordMeal() {
  const meal = mealOf().filter(({ id }) => foodById.has(id));
  if (!meal.length || state.busy) return;
  const { items } = ChatEngine.mealCard(meal, foodById);
  daily.day = null;
  saveDays(DayLog.add(daily.log, DayLog.dateKey(new Date()), $("record-slot").value, items));
  // 「拿掉滷肉飯」 under the last answer has nothing left to do.
  const last = currentConversation().turns.findLast(({ role }) => role === "bot");
  if (last) last.answer.suggestions = [];
  $("suggestions").innerHTML = "";
  editMeal((foods) => { foods.length = 0; });
  showTab("day");
}

function renderSlip() {
  const meal = mealOf().filter(({ id }) => foodById.has(id));
  $("slip-button").textContent = meal.length ? `這一餐 ${meal.length} 道` : "這一餐";
  if (!meal.length) {
    $("slip-body").innerHTML = '<p class="slip-empty">還沒有東西。說「我吃了滷肉飯」，或上傳照片後按「加到這一餐」。</p>';
    return;
  }
  const { items, total, daily } = ChatEngine.mealCard(meal, foodById);
  const rows = [["熱量", "kcal", "kcal"], ["蛋白質", "protein", "g"], ["脂肪", "fat", "g"], ["碳水", "carbs", "g"]];
  $("slip-body").innerHTML = `<ol class="slip-items">${items.map((item, index) => `<li>
      ${slipName(item)}<b>${item.kcal}</b>
      <div class="slip-edit">
        <select data-portion="${index}" aria-label="${escapeHtml(item.title)}的份量">${Object.entries(ChatEngine.PORTIONS).map(([key, [label]]) =>
          `<option value="${key}"${key === item.portion ? " selected" : ""}>${label}</option>`).join("")}</select>
        <button type="button" data-count="${index}" data-step="-0.5" aria-label="少半份">−</button><span>${item.count} 份</span>
        <button type="button" data-count="${index}" data-step="0.5" aria-label="多半份">+</button>
        <button type="button" class="slip-remove" data-remove="${index}">刪除</button>
      </div></li>`).join("")}</ol>
    <p class="slip-total"><span>合計</span><strong>${total.kcal}</strong> kcal</p>
    <dl class="slip-bars">${rows.map(([label, key, unit]) => `<div class="${key}"><dt>${label}</dt><dd>${total[key]} ${unit}</dd>
      <dd class="slip-share">${daily[key]}%</dd><span class="slip-bar"><i style="width:${Math.min(100, daily[key])}%"></i></span></div>`).join("")}</dl>
    <p class="slip-note">百分比是和成人一天 2000 kcal 的參考值比。份量是店家一份的估算，實際會因店家不同。</p>
    ${recordHtml()}
    <button type="button" class="action-outline" data-send="清空這一餐">清空</button>`;
}

function editMeal(change) {
  const conversation = currentConversation();
  if (!conversation || state.busy) return;
  const meal = mealOf().map((item) => ({ ...item }));
  change(meal);
  conversation.context = { ...conversation.context, meal: meal.filter(({ count }) => count > 0) };
  saveStore();
  renderSlip();
}

$("slip-body").addEventListener("change", (event) => {
  const index = event.target.dataset.portion;
  if (index !== undefined) editMeal((meal) => { meal[Number(index)].portion = event.target.value; });
});
$("slip-body").addEventListener("click", (event) => {
  const { count, step, remove } = event.target.dataset;
  if (count !== undefined) editMeal((meal) => { meal[Number(count)].count = Math.min(20, meal[Number(count)].count + Number(step)); });
  if (event.target.dataset.record !== undefined) recordMeal();
  if (remove !== undefined) editMeal((meal) => { meal.splice(Number(remove), 1); });
});
$("slip-button").addEventListener("click", () => {
  const open = $("slip").classList.toggle("is-open");
  $("slip-button").setAttribute("aria-expanded", String(open));
});

function render(typing = false) {
  learnFoods();
  renderSlip();
  renderDay();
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

// box: the part of the photo to keep, in fractions of its size.
function toDataUrl(image, side, quality, box = { x: 0, y: 0, w: 1, h: 1 }) {
  const canvas = document.createElement("canvas");
  const width = image.naturalWidth * box.w;
  const height = image.naturalHeight * box.h;
  const factor = Math.min(1, side / Math.max(width, height));
  canvas.width = Math.max(1, Math.round(width * factor));
  canvas.height = Math.max(1, Math.round(height * factor));
  const context = canvas.getContext("2d", { alpha: false });
  context.fillStyle = "#fff";
  context.fillRect(0, 0, canvas.width, canvas.height);
  context.drawImage(image, image.naturalWidth * box.x, image.naturalHeight * box.y, width, height, 0, 0, canvas.width, canvas.height);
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
    state.image = image;
    state.photo = { image, data: toDataUrl(image, 900, 0.9), thumb: toDataUrl(image, 260, 0.72), card: toDataUrl(image, 640, 0.75), name: file.name || "貼上的照片" };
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

// ---------- several dishes in one photo: every box is recognised by itself ----------

const MAX_BOXES = 6;
const split = { boxes: [], start: null };

function stagePoint(event) {
  const area = $("split-image").getBoundingClientRect();
  const clamp = (value) => Math.min(1, Math.max(0, value));
  return { x: clamp((event.clientX - area.left) / area.width), y: clamp((event.clientY - area.top) / area.height) };
}

function drawBoxes(extra) {
  $("split-boxes").innerHTML = [...split.boxes, ...(extra ? [extra] : [])].map((box, index) =>
    `<span style="left:${box.x * 100}%;top:${box.y * 100}%;width:${box.w * 100}%;height:${box.h * 100}%"><b>${index + 1}</b></span>`).join("");
  $("split-done").disabled = !split.boxes.length;
  $("split-done").textContent = split.boxes.length ? `辨識這 ${split.boxes.length} 道` : "辨識";
}

function boxBetween(a, b) {
  return { x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), w: Math.abs(a.x - b.x), h: Math.abs(a.y - b.y) };
}

$("photo-split").addEventListener("click", () => {
  split.boxes = [];
  $("split-image").src = state.photo.data;
  drawBoxes();
  $("split-dialog").showModal();
});
$("split-stage").addEventListener("pointerdown", (event) => {
  if (split.boxes.length >= MAX_BOXES) return;
  $("split-stage").setPointerCapture(event.pointerId);
  split.start = stagePoint(event);
});
$("split-stage").addEventListener("pointermove", (event) => { if (split.start) drawBoxes(boxBetween(split.start, stagePoint(event))); });
$("split-stage").addEventListener("pointerup", (event) => {
  if (!split.start) return;
  const box = boxBetween(split.start, stagePoint(event));
  split.start = null;
  if (box.w > 0.06 && box.h > 0.06) split.boxes.push(box);
  drawBoxes();
});
$("split-undo").addEventListener("click", () => { split.boxes.pop(); drawBoxes(); });
$("split-cancel").addEventListener("click", () => $("split-dialog").close());
// The part of the last photo with the food (view.box), with room around it.
function zoomPhoto() {
  const conversation = currentConversation();
  const view = conversation?.turns[conversation.turns.length - 1]?.answer?.view;
  const image = state.lastPhoto?.image;
  if (!view || !image || state.busy) return;
  const [left, top, right, bottom] = view.box.map((value) => value / 1000);
  const [w, h] = [(right - left) * 1.4, (bottom - top) * 1.4].map((side) => Math.min(1, side));
  const box = { x: Math.min(1 - w, Math.max(0, (left + right - w) / 2)), y: Math.min(1 - h, Math.max(0, (top + bottom - h) / 2)), w, h };
  state.photo = { data: toDataUrl(image, 900, 0.9, box), thumb: toDataUrl(image, 260, 0.72, box), card: toDataUrl(image, 640, 0.75, box), name: "放大的照片" };
  void send("放大再認一次");
}

// ---------- the camera, with a circle to put the food in ----------

const camera = { stream: null };

function closeCamera() {
  camera.stream?.getTracks().forEach((track) => track.stop());
  camera.stream = null;
  $("camera-video").srcObject = null;
  $("camera-shoot").disabled = true;
}

async function openCamera() {
  setError();
  $("camera-dialog").showModal();
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment", width: { ideal: 1920 } } });
    if (!$("camera-dialog").open) {   // closed while the browser was asking
      stream.getTracks().forEach((track) => track.stop());
      return;
    }
    camera.stream = stream;
    $("camera-video").srcObject = stream;
  } catch (error) {
    $("camera-dialog").close();
    setError(error.name === "NotAllowedError" ? "瀏覽器沒有允許使用相機，可以改用左邊的按鈕附加照片。" : "這台裝置找不到可以用的相機，可以改用左邊的按鈕附加照片。");
  }
}

$("camera-button").hidden = !navigator.mediaDevices?.getUserMedia;
$("camera-button").addEventListener("click", () => { void openCamera(); });
$("camera-video").addEventListener("loadeddata", () => { $("camera-shoot").disabled = false; });
$("camera-dialog").addEventListener("close", closeCamera);
$("camera-cancel").addEventListener("click", () => $("camera-dialog").close());
$("camera-shoot").addEventListener("click", () => {
  const video = $("camera-video");
  const canvas = document.createElement("canvas");
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  canvas.getContext("2d").drawImage(video, 0, 0);
  canvas.toBlob((blob) => {
    $("camera-dialog").close();
    if (blob) void pickPhoto(new File([blob], "剛拍的照片.jpg", { type: "image/jpeg" }));
  }, "image/jpeg", 0.92);
});

$("photo-plate").addEventListener("click", () => { void send("這是便當，分開算每樣菜"); });
$("split-done").addEventListener("click", async () => {
  const { image } = state;
  $("split-dialog").close();
  for (const [index, box] of split.boxes.entries()) {
    state.photo = { data: toDataUrl(image, 900, 0.9, box), thumb: toDataUrl(image, 260, 0.72, box), name: `第 ${index + 1} 道` };
    await send("加到這一餐");
  }
});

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
  // 「這是便當，分開算每樣菜」 and 「只認一道菜」 look at the last photo again.
  const photo = state.photo || (AGAIN_RE.test(text) && state.lastPhoto?.conversation === state.store.current ? state.lastPhoto : null);
  if (state.busy || (!text && !photo)) return;
  setError();
  state.busy = true;
  $("send-button").disabled = true;
  const conversation = currentConversation() || newConversation();
  const before = plateAnswer();
  if (photo) state.lastPhoto = { ...photo, conversation: conversation.id };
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
      : await ChatEngine.respond(text, photo ? photo.data : null, conversation.context, recipes, sides);
    if (photo && (answer.cards || []).some(({ type }) => type === "plate")) answer.photo = photo.card || photo.thumb;
    else if (before) keepOutlines(before, answer);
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
  if (event.target.closest("[data-zoom]")) {
    zoomPhoto();
    return;
  }
  const action = event.target.closest("[data-send]");
  if (action) {
    void send(action.dataset.send);
    return;
  }
  const example = event.target.closest("[data-example]");
  if (example) {
    const item = EXAMPLES[Number(example.dataset.example)];
    if (item.photo) {
      input.value = item.message || "這是什麼？熱量多少？";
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

// 「加到這一餐」 on the other pages links here with #meal=<id>.
function addFromHash() {
  const match = location.hash.match(/^#meal=([\w-]+)$/);
  if (!match) return;
  history.replaceState(null, "", location.pathname + location.search);
  if (recipeById.has(match[1])) void send(`${recipeById.get(match[1]).title}加到這一餐`);
}
window.addEventListener("hashchange", addFromHash);

$("engine-note").textContent = engine !== "clip" ? "預覽模式：照片辨識需要完整版" : DATA.gemini ? "照片會傳給 Google Gemini 辨識" : "";
// Gemini lists every food by itself.
$("photo-plate").hidden = Boolean(DATA.gemini);
if (DATA.gemini) document.querySelector(".sidebar-note").textContent = "營養來自資料庫的食譜和食藥署資料；資料庫沒有的食物標示「Gemini 估計」";
state.store = loadStore();
if (!currentConversation()) {
  const empty = state.store.conversations.find(({ turns }) => !turns.length);
  state.store.current = empty ? empty.id : null;
}
render();
addFromHash();
