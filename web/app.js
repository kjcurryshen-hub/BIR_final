const $ = (id) => document.getElementById(id);
const { recipes, engine, sample, wheel = [], stories = {}, links = {}, eat = null } = JSON.parse($("app-data").textContent);
const recipeById = new Map(recipes.map((recipe) => [recipe.id, recipe]));
const formatNumber = new Intl.NumberFormat("zh-TW", { maximumFractionDigits: 1 });
// Whole grams from 10 g up; one decimal below, where it still matters (salt, spices).
const formatGrams = (value) => formatNumber.format(value >= 10 ? Math.round(value) : Math.round(value * 10) / 10);
const maxPhotoBytes = 15 * 1024 * 1024;
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const form = $("search-form");
const queryInput = $("query");
const photoInput = $("photo-input");
const uploadField = $("upload-field");
const modal = $("recipe-dialog");
const tabs = [...document.querySelectorAll("[data-mode]")];
const chatPage = links.chat || "chat.html";
const placesPage = links.places || "places.html";
const DAILY = { kcal: 2000, protein: 60, fat: 65, carbs: 300 };

const state = {
  mode: "text",
  photo: null,
  photoRequest: 0,
  searchRequest: null,
  recipe: null,
  portions: 0,
  people: null,
  category: "",
  sort: "",
};

function escapeHtml(value) {
  const chars = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
  return String(value).replace(/[&<>"']/g, (match) => chars[match]);
}

function setError(message = "") {
  const element = $("search-error");
  element.hidden = !message;
  element.textContent = message;
}

function setBusy(busy) {
  $("search-button").disabled = busy;
  $("search-button").textContent = busy ? (engine === "clip" ? "CLIP 編碼中" : "比對中") : "搜尋";
  $("recipe-grid").setAttribute("aria-busy", String(busy));
  document.body.classList.toggle("is-searching", busy);
  if (busy) {
    $("empty-state").hidden = true;
    $("recipe-grid").innerHTML = Array.from({ length: 3 }, () => `
      <div class="recipe-card skeleton" aria-hidden="true">
        <span class="card-photo"></span>
        <span class="card-copy"><span class="bone wide"></span><span class="bone"></span><span class="bone short"></span></span>
      </div>`).join("");
  }
}

function cancelSearch() {
  const wasSearching = Boolean(state.searchRequest);
  if (state.searchRequest) state.searchRequest.abort();
  state.searchRequest = null;
  setBusy(false);
  if (wasSearching) renderBrowse();
}

/* ---------- result cards ---------- */

function chip(text, kind = "") {
  return `<span class="chip ${kind}">${escapeHtml(text)}</span>`;
}

function similarityLabel(value) {
  return engine === "clip" ? value.toFixed(2) : `${Math.round(value * 100)}%`;
}

function reasonChips(result, mode, target) {
  const s = result.signals || {};
  const chips = [];
  if (s.name_match) chips.push(chip("菜名命中", "hit"));
  if (s.matched_ingredients?.length) chips.push(chip("食材：" + s.matched_ingredients.slice(0, 3).join("、"), "hit"));
  if (s.matched_terms?.length) chips.push(chip("關鍵字：" + s.matched_terms.slice(0, 3).join("、"), "hit"));
  if (engine === "clip" && mode !== "image") {
    if (target === "photo") chips.push(chip("文字↔照片 " + similarityLabel(s.photo_similarity), "vector"));
    else chips.push(chip("語意相似 " + similarityLabel(s.text_similarity), "vector"));
  }
  if (s.image_similarity !== undefined && engine === "clip" && !recipeById.get(result.id)?.image) {
    chips.push(chip("尚無照片，以菜名比對", "vector"));
  } else if (s.image_similarity !== undefined) {
    chips.push(chip((engine === "clip" ? "照片相似 " : "外觀相近 ") + similarityLabel(s.image_similarity), "vector"));
  }
  if (s.text_rank) chips.push(chip(`文字第 ${s.text_rank} 名 · 圖片第 ${s.image_rank} 名`, "fusion"));
  (result.conditions || []).forEach((reason) => chips.push(chip(reason, reason.startsWith("✗") ? "miss" : "ok")));
  if (result.pantry) {
    const { have, missing } = result.pantry;
    chips.push(chip(`已有 ${have.length}/${have.length + missing.length} 樣`, "ok"));
    if (missing.length) chips.push(chip("還缺：" + missing.slice(0, 3).join("、") + (missing.length > 3 ? "…" : ""), "miss"));
  }
  return chips.join("");
}

function photoTag(recipe, attrs = 'alt="" loading="lazy" decoding="async"') {
  if (!recipe.image) {
    return `<span class="drawn-photo">${DishArt.svg(recipe)}<small>示意圖</small></span>`;
  }
  return `<img src="${escapeHtml(recipe.image)}" ${attrs} style="object-position:${escapeHtml(recipe.photo_position)}">`;
}

const CATEGORIES = [["", "全部"], ["snack", "小吃"], ["main", "飯麵"], ["bowl-soup", "湯麵粥"], ["dish", "菜餚"], ["soup", "湯和鍋"],
  ["sweet", "甜湯冰品"], ["pastry", "糕餅點心"], ["drink", "飲料"]];

// When browsing, the dishes on the turntable and other well-known snacks come first, then the order of the catalog.
const WELL_KNOWN = [...wheel.map(({ id }) => id),
  "bubble-tea", "xiaolongbao", "gong-wan-soup", "danzai-noodles", "coffin-bread", "eel-noodles", "shrimp-roll",
  "rice-pudding-wagui", "pepper-bun", "oyster-vermicelli", "pork-ribs-herbal-soup", "taro-balls", "iron-egg",
  "fish-ball-soup", "caozai-guo", "tempura-tianbula", "pork-thick-soup", "hakka-rice-noodles", "fried-rice-noodles",
  "lei-cha", "peanut-mochi", "sun-cake", "pineapple-cake", "rou-yuan", "egg-yolk-pastry", "chiayi-turkey-rice",
  "grass-jelly", "papaya-milk", "stewed-pig-trotters", "fish-soup-rice-noodles", "scallion-pancake",
  "smoked-duck", "hakka-mochi", "wonton-soup", "mi-tai-mu", "pumpkin-rice-noodles", "grilled-squid"];
function browseRank(recipe) {
  const rank = WELL_KNOWN.indexOf(recipe.id);
  return rank < 0 ? WELL_KNOWN.length : rank;
}

function categoryOf(recipe) {
  const category = recipe.portion_rule?.category;
  return category === "sweet-soup" || category === "ice" ? "sweet" : category;
}

function cardHtml(recipe, index, extra = "") {
  return `
    <button class="recipe-card" type="button" data-recipe="${escapeHtml(recipe.id)}" style="--delay:${Math.min(index, 12) * 70}ms">
      <span class="card-photo">
        ${photoTag(recipe)}
        ${extra ? `<span class="rank-badge${index === 0 ? " is-top" : ""}">#${index + 1}</span>` : ""}
        <span class="card-tags">${(recipe.tags || []).slice(0, 2).map((tag) => `<span>${escapeHtml(tag)}</span>`).join("")}</span>
      </span>
      <span class="card-copy">
        <span class="card-title-row">
          <span class="card-title">${escapeHtml(recipe.title)}</span>
          <span class="card-time">${recipe.minutes} 分</span>
        </span>
        <span class="card-ingredients">${escapeHtml(recipe.main_ingredients.join("、"))}</span>
        <span class="card-kcal"><b>${Math.round(recipe.nutrition.kcal)}</b> kcal<i>蛋白質 ${formatNumber.format(recipe.nutrition.protein)} g</i></span>
        ${extra}
      </span>
    </button>`;
}

function renderBrowse() {
  const shown = recipes.filter((recipe) => !state.category || categoryOf(recipe) === state.category);
  const [key, direction] = state.sort.split("-");
  if (key) shown.sort((a, b) => (a.nutrition[key] - b.nutrition[key]) * (direction === "asc" ? 1 : -1));
  else shown.sort((a, b) => browseRank(a) - browseRank(b));
  $("results-title").textContent = "全部小吃";
  $("result-count").textContent = `${shown.length} 道`;
  $("browse-tools").hidden = false;
  $("reset-results").hidden = true;
  $("applied-conditions").hidden = true;
  $("empty-state").hidden = true;
  $("recipe-grid").classList.remove("is-results");
  // The dishes with a photo first, then the ones with a drawing; a sort by numbers keeps its own order.
  if (!key) shown.sort((a, b) => Boolean(b.image) - Boolean(a.image));
  $("recipe-grid").innerHTML = shown.map((recipe, i) => cardHtml(recipe, i)).join("");
  document.querySelectorAll("[data-category]").forEach((button) =>
    button.setAttribute("aria-pressed", String(button.dataset.category === state.category)));
}

// A photo of food the database does not have (data/unknown_labels.json): only the closest dishes, as a reference.
const REFERENCE_RESULTS = 3;
const NOTHING_FITS = 0.6;   // as in retrieval.py

function renderResults(response, mode, target) {
  const unknown = mode === "image" ? response.unknown : null;
  let results = response.results.filter(({ id }) => recipeById.has(id));
  if (unknown) results = results.slice(0, REFERENCE_RESULTS);
  state.people = response.people || null;
  $("browse-tools").hidden = true;
  $("results-title").textContent = "搜尋結果";
  // Nothing in the database fits well (「披薩」): the closest dishes are only a reference.
  const weak = !unknown && results.length > 0 && Math.max(...results.map(({ fit }) => fit)) < NOTHING_FITS;
  $("result-count").textContent = `${results.length} 道料理${unknown ? "（僅供參考）" : weak ? "（沒有很相符的料理，僅供參考）" : ""}`;
  $("reset-results").hidden = false;
  const conditions = response.conditions || [];
  $("applied-conditions").hidden = conditions.length === 0 && !unknown;
  $("applied-conditions").innerHTML = unknown
    ? `<span>這看起來像</span>${chip(unknown.name, "miss")}<span>不是資料庫裡的台灣小吃，以下是照片最接近的 ${results.length} 道台灣菜，只當參考。</span>`
    : conditions.length
      ? `<span>已套用條件</span>${conditions.map((label) => chip(label, "condition")).join("")}`
      : "";
  $("empty-state").hidden = results.length !== 0;
  $("empty-hint").textContent = conditions.length
    ? "沒有料理同時符合所有條件，試著放寬時間、熱量或食材限制。"
    : "可以換個料理名稱或只輸入一種食材試試。";
  $("recipe-grid").classList.add("is-results");
  $("recipe-grid").innerHTML = results.map((result, i) => {
    const recipe = recipeById.get(result.id);
    const relative = Math.max(0.04, Math.min(1, result.fit));
    const extra = `
      <span class="match-meter" title="和搜尋內容的相符程度">
        <span class="meter-track"><span class="meter-fill" style="--value:${relative.toFixed(3)}"></span></span>
        <span class="meter-label">${Math.round(relative * 100)}%</span>
      </span>
      <span class="reasons">${reasonChips(result, mode, target)}</span>`;
    return cardHtml(recipe, i, extra);
  }).join("");
}

/* ---------- search modes and photo ---------- */

function moveIndicator() {
  const active = tabs.find((tab) => tab.dataset.mode === state.mode);
  const indicator = $("mode-indicator");
  indicator.style.width = `${active.offsetWidth}px`;
  indicator.style.transform = `translateX(${active.offsetLeft}px)`;
}

function changeMode(mode) {
  state.mode = mode;
  cancelSearch();
  setError();
  tabs.forEach((tab) => tab.setAttribute("aria-pressed", String(tab.dataset.mode === mode)));
  moveIndicator();
  $("query-field").hidden = mode === "image";
  uploadField.hidden = mode === "text";
  $("match-options").hidden = mode !== "text";
  $("text-examples").hidden = mode !== "text";
  $("sample-photo").hidden = mode === "text";
  queryInput.placeholder = mode === "hybrid"
    ? "例如有雞肉和青菜、熱量不要太高"
    : "例如蚵仔和雞蛋，外皮煎得酥脆";
  showLiveConditions();
}

function showPhoto() {
  const selection = state.photo;
  $("photo-selection").hidden = !selection;
  $("photo-pick").hidden = Boolean(selection);
  $("sample-photo").hidden = state.mode === "text" || Boolean(selection);
  $("sample-credit").hidden = state.mode === "text" || !selection?.isSample;
  if (selection) {
    $("photo-thumb").src = selection.url;
    $("photo-replace").textContent = selection.name;
    $("photo-replace").setAttribute("aria-label", "更換照片 " + selection.name);
  } else {
    $("photo-thumb").removeAttribute("src");
    photoInput.value = "";
  }
}

async function preparePhoto(source) {
  const photo = await PreviewSearch.loadPhoto(source);
  const canvas = document.createElement("canvas");
  const factor = Math.min(1, 900 / Math.max(photo.naturalWidth, photo.naturalHeight));
  canvas.width = Math.max(1, Math.round(photo.naturalWidth * factor));
  canvas.height = Math.max(1, Math.round(photo.naturalHeight * factor));
  const context = canvas.getContext("2d", { alpha: false });
  context.fillStyle = "#fff";
  context.fillRect(0, 0, canvas.width, canvas.height);
  context.drawImage(photo, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL("image/jpeg", 0.9);
}

async function selectPhoto(source, name, isSample = false) {
  const request = ++state.photoRequest;
  cancelSearch();
  setError();
  try {
    const url = await preparePhoto(source);
    if (request !== state.photoRequest) return;
    state.photo = { url, name, isSample };
    showPhoto();
  } catch {
    if (request === state.photoRequest) setError("照片無法讀取，請換一張 JPG、PNG 或 WebP。");
  }
}

async function pickFile(file) {
  if (!file) return;
  if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
    setError("請選擇 JPG、PNG 或 WebP 格式的照片。");
    return;
  }
  if (file.size > maxPhotoBytes) {
    setError("照片需小於 15 MB。");
    return;
  }
  const source = URL.createObjectURL(file);
  try {
    await selectPhoto(source, file.name || "貼上的照片");
  } finally {
    URL.revokeObjectURL(source);
  }
}

function clearPhoto() {
  state.photoRequest += 1;
  state.photo = null;
  cancelSearch();
  setError();
  showPhoto();
}

function reset() {
  form.reset();
  clearPhoto();
  changeMode("text");
  state.people = null;
  renderBrowse();
}

function showLiveConditions() {
  const box = $("live-conditions");
  const labels = state.mode === "image" ? [] : QueryConditions.labels(QueryConditions.parse(queryInput.value));
  box.innerHTML = labels.length ? `<span>偵測到條件</span>${labels.map((label) => chip(label, "condition")).join("")}` : "";
}

async function apiSearch(payload, signal) {
  const response = await fetch("./api/search", {
    method: "POST",
    signal,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "搜尋失敗，請再試一次。");
  return result;
}

async function submitSearch(event) {
  event.preventDefault();
  const { mode, photo } = state;
  const query = mode === "image" ? "" : queryInput.value.trim();
  const target = mode === "text" ? new FormData(form).get("target") : "recipe";
  if (mode !== "image" && !query) {
    setError("請輸入料理名稱、食材或描述。");
    queryInput.focus();
    return;
  }
  if (mode !== "text" && !photo) {
    setError("請先上傳一張料理照片。");
    $("photo-pick").focus();
    return;
  }

  const payload = { mode, target, query, photo: mode === "text" ? null : photo.url };
  cancelSearch();
  const request = new AbortController();
  state.searchRequest = request;
  setError();
  setBusy(true);
  try {
    const [response] = await Promise.all([
      engine === "clip" ? apiSearch(payload, request.signal) : PreviewSearch.search(payload, recipes),
      new Promise((resolve) => setTimeout(resolve, reduceMotion ? 0 : 450)),
    ]);
    if (state.searchRequest === request) {
      state.searchRequest = null;
      setBusy(false);
      renderResults(response, mode, target);
      $("results-title").focus({ preventScroll: true });
      $("results-title").scrollIntoView({ block: "start" });
    }
  } catch (error) {
    if (state.searchRequest === request) {
      state.searchRequest = null;
      setBusy(false);
      renderBrowse();
      setError(error.message || "搜尋失敗，請再試一次。");
    }
  }
}

/* ---------- recipe dialog ---------- */

function ingredientRows(recipe, portions) {
  return recipe.ingredients.map(({ name, grams, source_text: original, nutrient_sample: sample, nutrient_note: note }) => `<tr
    title="${escapeHtml(`原食譜：${original || name}｜營養對應：${sample || "—"}${note ? "（" + note + "）" : ""}`)}">
    <th scope="row">${escapeHtml(name)}${note ? '<sup class="approx" aria-label="估算">≈</sup>' : ""}</th>
    <td>${formatGrams(grams * portions / recipe.servings)} g</td>
  </tr>`).join("");
}

function link(url, label) {
  if (!url) return escapeHtml(label);
  let safeUrl;
  try { safeUrl = new URL(url); } catch { return escapeHtml(label); }
  if (safeUrl.protocol !== "https:") return escapeHtml(label);
  return `<a href="${escapeHtml(safeUrl.href)}" target="_blank" rel="noopener noreferrer">${escapeHtml(label)}</a>`;
}

function macroDonut(nutrition) {
  const energy = { protein: nutrition.protein * 4, fat: nutrition.fat * 9, carbs: nutrition.carbs * 4 };
  const total = energy.protein + energy.fat + energy.carbs || 1;
  const p = (energy.protein / total) * 100;
  const f = (energy.fat / total) * 100;
  const c = 100 - p - f;
  return `
    <div class="macro-visual">
      <div class="donut" style="--p:${p.toFixed(1)};--f:${f.toFixed(1)}" role="img"
        aria-label="熱量來源：蛋白質 ${Math.round(p)}%、脂肪 ${Math.round(f)}%、碳水化合物 ${Math.round(c)}%">
        <span><b data-count="${nutrition.kcal}">0</b><small>kcal / 份</small></span>
      </div>
      <ul class="macro-legend">
        <li class="protein"><i></i>蛋白質 <b>${Math.round(p)}%</b></li>
        <li class="fat"><i></i>脂肪 <b>${Math.round(f)}%</b></li>
        <li class="carbs"><i></i>碳水 <b>${Math.round(c)}%</b></li>
      </ul>
    </div>`;
}

function dailyBars(nutrition) {
  const rows = [
    ["熱量", "kcal", nutrition.kcal, DAILY.kcal, "kcal"],
    ["蛋白質", "protein", nutrition.protein, DAILY.protein, "g"],
    ["脂肪", "fat", nutrition.fat, DAILY.fat, "g"],
    ["碳水化合物", "carbs", nutrition.carbs, DAILY.carbs, "g"],
  ];
  return `<dl class="daily-bars">${rows.map(([label, key, value, daily, unit]) => {
    const ratio = value / daily;
    return `<div class="${key}">
      <dt>${label}</dt>
      <dd><b>${formatNumber.format(value)}</b> <small>${unit}</small>
        <span class="bar"><span style="--value:${Math.min(1, ratio).toFixed(3)}"></span></span>
        <small class="daily">${Math.round(ratio * 100)}% 每日參考值</small></dd>
    </div>`;
  }).join("")}</dl>`;
}

function similarHtml(items) {
  if (!items?.length) return "";
  return items.map(({ id, score }) => {
    const recipe = recipeById.get(id);
    if (!recipe) return "";
    return `<button type="button" class="similar-card" data-recipe="${escapeHtml(id)}">
      ${photoTag(recipe, 'alt=""')}
      <span><b>${escapeHtml(recipe.title)}</b><small>${engine === "clip" ? "照片相似 " + score.toFixed(2) : "外觀相近 " + Math.round(score * 100) + "%"}</small></span>
    </button>`;
  }).join("");
}

async function fillSimilar(recipe) {
  const box = $("similar-list");
  if (!box) return;
  try {
    const items = recipe.similar || await PreviewSearch.similar(recipe, recipes);
    if (state.recipe === recipe) box.innerHTML = similarHtml(items) || (recipe.image
      ? "<p>目前沒有其他料理可比較。</p>"
      : "<p>這道菜還沒有照片，無法比較外觀。</p>");
  } catch {
    box.innerHTML = "<p>相似料理暫時無法計算。</p>";
  }
}

function countUp(root) {
  root.querySelectorAll("[data-count]").forEach((element) => {
    const target = Number(element.dataset.count);
    if (reduceMotion) { element.textContent = formatNumber.format(target); return; }
    const start = performance.now();
    const step = (now) => {
      const t = Math.min(1, (now - start) / 900);
      element.textContent = formatNumber.format(Math.round(target * (1 - (1 - t) ** 3)));
      if (t < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });
}

// Credit line of the main photo: Wikimedia author and license, own photo, or the dataset it came from.
function photoCredit(recipe) {
  const source = recipe.image ? recipe.photo_source : null;
  if (!source) return "這道菜還沒有可用的照片，畫面上是依料理顏色畫的示意圖。";
  if (source.source_type === "dataset") {
    return `照片來源：${link(source.url, source.dataset)}（${escapeHtml(source.license || "學術使用")}，已縮放轉檔）。`;
  }
  if (source.source_type === "own") return "照片為本專案自行拍攝。";
  return `照片 ${link(source.url, source.credit)}（${link(source.license_url, source.license)}，已縮放轉檔，部分裁切）。`;
}

// 「其他推薦小吃」: dishes of the same kind or with the same main ingredients, then the ones closest in calories.
function recommended(recipe) {
  const points = (other) => (categoryOf(other) === categoryOf(recipe) ? 2 : 0)
    + other.main_ingredients.filter((name) => recipe.main_ingredients.includes(name)).length * 1.5
    + (other.tags || []).filter((tag) => (recipe.tags || []).includes(tag)).length * .5
    + (other.image ? .8 : 0) - Math.abs(other.nutrition.kcal - recipe.nutrition.kcal) / 600;
  return recipes.filter((other) => other !== recipe).map((other) => [points(other), other]).sort((a, b) => b[0] - a[0]).slice(0, 6).map(([, other]) => other);
}

// A dish as a round plate that turns while the page scrolls (--spin, see turnPlates).
function roundPlate(recipe) {
  const plate = wheel.find(({ id }) => id === recipe.id);
  return `<span class="spinning-plate">${plate ? `<img src="${escapeHtml(plate.image)}" alt="">` : photoTag(recipe, 'alt=""')}</span>`;
}

function storyHtml(recipe) {
  const story = stories[recipe.id];
  if (!story) return "";
  return `<section class="dish-story"><h3>背景故事</h3><p>${escapeHtml(story.text)}</p>
    <p class="story-source">參考：${link(story.url, story.source)}</p></section>`;
}

// Where to eat the dish: a small drawn map with every shop as a dot, and a few shops. All of it opens 「找店家」.
function whereHtml(recipe) {
  const { area, cities, counties, dishes } = eat;
  const found = dishes[recipe.id];
  const page = `${placesPage}#dish=${encodeURIComponent(recipe.id)}`;
  if (!found) {
    const query = encodeURIComponent(`${recipe.title} 台南 高雄`);
    return `<section class="dish-where is-empty" id="dish-where"><h3>哪裡吃得到</h3>
      <p>${area}的店家資料裡沒有寫${escapeHtml(recipe.title)}的店。<a href="https://www.google.com/maps/search/?api=1&query=${query}" target="_blank" rel="noopener noreferrer">在 Google 地圖找找看</a></p></section>`;
  }
  const total = Object.values(found.cities).reduce((sum, count) => sum + count, 0);
  const land = counties.map(({ path }) => path).join("");
  const size = found.dots.length > 150 ? 9 : found.dots.length > 40 ? 12 : 16;
  return `<section class="dish-where" id="dish-where">
    <div>
      <h3>哪裡吃得到</h3>
      <p>${area}有 <b>${total}</b> 家店賣${escapeHtml(recipe.title)}</p>
      <div class="where-cities">${cities.filter((city) => found.cities[city]).map((city) =>
        `<a href="${page}&city=${encodeURIComponent(city)}">${city} <b>${found.cities[city]}</b></a>`).join("")}</div>
      <ul>${found.shops.map((shop) => `<li><a href="${page}&shop=${encodeURIComponent(shop.name)}"><b>${escapeHtml(shop.name)}</b>${(shop.awards || []).map((name) => `<i>${escapeHtml(name)}</i>`).join("")}<small>${escapeHtml(shop.address)}</small></a></li>`).join("")}</ul>
      <a class="action-primary" href="${page}">看全部店家</a>
    </div>
    <a class="where-map" href="${page}" aria-label="打開${escapeHtml(recipe.title)}的店家地圖">
      <svg viewBox="10 278 1080 1345" aria-hidden="true">
        <path class="where-side" d="${land}" transform="translate(5 17)"/>
        ${counties.map(({ path }) => `<path class="where-land" d="${path}"/>`).join("")}
        ${[["嘉義", 690, 520], ["台南", 420, 720], ["高雄", 690, 1040]].map(([name, x, y]) => `<text x="${x}" y="${y}">${name}</text>`).join("")}
        ${found.dots.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="${size}"/>`).join("")}
      </svg>
    </a>
  </section>`;
}

// Opening a dish adds an entry to the browser's history, so 「上一頁」 returns to the list.
let dishInHistory = false;
function openRecipe(id, fromHash = false) {
  const recipe = recipeById.get(id);
  if (!recipe) return;
  state.recipe = recipe;
  state.portions = state.people || recipe.servings;
  const photo = photoCredit(recipe);
  const datasetPhoto = recipe.photo_source?.source_type === "dataset"
    ? `<p class="photo-note"><small>照片來源：${escapeHtml(recipe.photo_source.dataset)}（學術使用）</small></p>` : "";
  const ref = recipe.nutrition_reference;
  // Portions counted as 「不含湯水」 divide the raw ingredient weight; a finished sample is a ready-to-eat weight.
  const rawWeight = (recipe.adjustments || []).some((item) => item.includes("不含湯水"))
    ? (ref ? "食材加總的一份重量以生食材計。" : `一份的重量以生食材計${["soup", "bowl-soup"].includes(recipe.portion_rule?.category) ? "，不含湯水" : ""}。`) : "";
  const nutritionNote = (ref
    ? `熱量採食藥署市售成品樣本「${escapeHtml(ref.sample)}」× 店家份量 ${escapeHtml(ref.portion)}（約 ${ref.grams} g）；用食材加總估算則是每份約 ${formatNumber.format(recipe.nutrition_ingredients.kcal)} kcal。`
    : `熱量依食材重量與店家份量（一份約 ${recipe.portion_rule ? recipe.portion_rule.grams : "—"} g）換算。`) + rawWeight;
  const dataset = recipe.source.dataset ? `（資料集 ${link(recipe.source.dataset_url, recipe.source.dataset)}）` : "";
  $("recipe-detail").innerHTML = `
    <header class="dish-top">
      <div class="dish-name">
        <p class="detail-tags">${(recipe.tags || []).map((tag) => `<span>${escapeHtml(tag)}</span>`).join("")}</p>
        <h2 id="recipe-title">${escapeHtml(recipe.title)}</h2>
        <p class="dish-intro">${escapeHtml(recipe.description)}</p>
        <div class="detail-actions">
          <a class="action-primary" href="${chatPage}#meal=${encodeURIComponent(recipe.id)}">加到這一餐</a>
          <a class="action-outline" href="${placesPage}#dish=${encodeURIComponent(recipe.id)}">在地圖上找店家</a>
        </div>
        ${datasetPhoto}
      </div>
      <div class="dish-plate">${roundPlate(recipe)}${recipe.image ? "" : "<small>示意圖</small>"}</div>
      <dl class="dish-facts">
        <div><dt>一份熱量</dt><dd>${Math.round(recipe.nutrition.kcal)} kcal</dd></div>
        <div><dt>蛋白質</dt><dd>${formatNumber.format(recipe.nutrition.protein)} g</dd></div>
        <div><dt>主要食材</dt><dd>${escapeHtml(recipe.main_ingredients.slice(0, 3).join("、"))}</dd></div>
        <div><dt>自己做</dt><dd>約 ${recipe.minutes} 分鐘，${recipe.servings} 份</dd></div>
      </dl>
    </header>
    <div class="detail-body">
      ${storyHtml(recipe)}
      <section aria-label="每人份預估營養" class="nutrition-panel">
        <h3>每人份預估營養</h3>
        <p class="nutrition-note">${nutritionNote}</p>
        <div class="nutrition-layout">
          ${macroDonut(recipe.nutrition)}
          ${dailyBars(recipe.nutrition)}
        </div>
      </section>
      ${whereHtml(recipe)}
      <section class="more-dishes">
        <h3>其他推薦小吃</h3>
        <div class="more-list">${recommended(recipe).map((other) => `<button type="button" data-recipe="${escapeHtml(other.id)}">
          ${roundPlate(other)}<b>${escapeHtml(other.title)}</b><small>${Math.round(other.nutrition.kcal)} kcal</small></button>`).join("")}</div>
      </section>
      <div class="detail-columns">
        <section>
          <div class="ingredient-heading">
            <h3>食材與份量</h3>
            <div class="portion-controls" aria-label="調整人份">
              <button type="button" class="round-button" data-portion="-1" aria-label="減少一人份">−</button>
              <output id="portions" aria-live="polite"></output>
              <button type="button" class="round-button" data-portion="1" aria-label="增加一人份">+</button>
            </div>
          </div>
          <table class="ingredients-table" aria-label="食材與重量"><tbody id="ingredient-rows"></tbody></table>
        </section>
        <section>
          <h3>料理步驟</h3>
          <ol class="recipe-steps">${recipe.steps.map((step) => `<li>${escapeHtml(step)}</li>`).join("")}</ol>
          ${recipe.steps_note ? `<p class="steps-note">${escapeHtml(recipe.steps_note)}</p>` : ""}
        </section>
      </div>
      <section class="similar-section">
        <h3>外觀相似的料理</h3>
        <p class="similar-note">${engine === "clip" ? "以 CLIP 圖片向量的 cosine similarity 排序" : "預覽模式以照片顏色與構圖估算"}</p>
        <div class="similar-list" id="similar-list"><p>計算中…</p></div>
      </section>
      <details class="detail-sources">
        <summary>食譜、照片與營養來源</summary>
        <p>食材與份量來源：${link(recipe.source.url, recipe.source.label)}${dataset}。${photo}</p>
        ${(recipe.adjustments || []).length ? `<p>份量調整：</p><ul>${recipe.adjustments.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>` : ""}
        <p>營養依 ${link("https://data.gov.tw/dataset/8543", "食藥署食品營養成分資料集")}換算，標 ≈ 的食材是用最接近的樣本估算（滑鼠移到食材上可看原食譜寫法與對應樣本）。每日參考值以 2000 kcal 成人飲食估算。</p>
        ${recipe.note ? `<p>${escapeHtml(recipe.note)}</p>` : ""}
      </details>
    </div>`;
  updatePortions(0);
  if (fromHash) dishInHistory = false;
  else if (modal.open) history.replaceState(null, "", `#recipe=${id}`);
  else { history.pushState(null, "", `#recipe=${id}`); dishInHistory = true; }
  if (!modal.open) modal.showModal();
  $("recipe-detail").scrollTop = 0;
  turnPlates();
  countUp($("recipe-detail"));
  void fillSimilar(recipe);
}

function turnPlates() {
  if (reduceMotion) return;
  // At most 45 degrees either way. The large plate starts upright; the others are upright in the middle of the window.
  const page = $("recipe-detail");
  const middle = page.clientHeight / 2;
  const turn = (plate, share) => plate.style.setProperty("--spin", `${(45 * Math.max(-1, Math.min(1, share))).toFixed(1)}deg`);
  turn(page.querySelector(".dish-plate .spinning-plate"), page.scrollTop / page.clientHeight);
  const top = page.getBoundingClientRect().top;
  page.querySelectorAll(".more-list .spinning-plate").forEach((plate) => {
    const box = plate.getBoundingClientRect();
    turn(plate, (middle - (box.top + box.height / 2 - top)) / middle * .8);
  });
}

function updatePortions(change) {
  state.portions = Math.min(12, Math.max(1, state.portions + change));
  $("portions").textContent = `${state.portions} 人份`;
  $("ingredient-rows").innerHTML = ingredientRows(state.recipe, state.portions);
  modal.querySelector('[data-portion="-1"]').disabled = state.portions === 1;
  modal.querySelector('[data-portion="1"]').disabled = state.portions === 12;
}

/* ---------- the round table on the cover ---------- */

// The cover is a round table seen from above with the plates of `wheel` around its edge. zoom 0 shows the whole table,
// zoom 1 sits down at it: the table is larger than the screen and the front plate is at the top of the circle.
// turn is the dish in front, also between two dishes while the table turns; it is not limited to 0…n.
// places: the dish on every plate. A drawn dish that is not one of `wheel` is a guest and takes a plate until the next draw.
const cover = {
  turn: 0, turnTarget: 0, zoom: 0, zoomTarget: 0, frame: 0, front: -1, size: null,
  wheelRun: 0, wheelTime: 0, wheelFree: false, scrollTime: 0, settle: 0, drag: null, dragged: false,
  places: wheel.map(({ id }) => id), guests: [], drawing: false, drawn: [],
};
const plateCount = wheel.length;
const wrap = (value) => ((value % plateCount) + plateCount) % plateCount;
const mix = (from, to, share) => from + (to - from) * share;
const ORBIT = .8;         // the plates' distance from the centre, as a share of the table's radius
const PLATE = .23;        // the size of a plate, likewise
const NAMES = .55;       // the dish names inside the plates, likewise
const DRAW_TIME = 3600;   // how long the table spins for a drawn dish, in milliseconds

function measureCover() {
  const width = $("cover").clientWidth;
  const height = $("cover").clientHeight;
  const narrow = width < 720;
  const whole = { radius: Math.min(.47 * height, .485 * width), y: height * (narrow ? .47 : .5) };
  const orbit = Math.min(.91 * height, 1.12 * width);
  const front = Math.min(.5 * height, .62 * width);
  const frontY = narrow ? Math.max(.3 * height, front / 2 + 84) : .285 * height;
  cover.size = { whole, front, near: { radius: orbit / ORBIT, y: frontY + orbit } };
  // The table is drawn at its near size and scaled down, so it stays sharp when sitting down.
  const side = 2 * cover.size.near.radius;
  Object.assign($("round-table").style, { width: `${side}px`, height: `${side}px`, margin: `${-side / 2}px 0 0 ${-side / 2}px` });
  $("cover-dish").style.top = `${frontY + front / 2 + (narrow ? 12 : 10)}px`;
  $("cover-whole").style.top = `${whole.y}px`;
  $("plates").classList.toggle("is-narrow", narrow);
  drawCover();
}

function drawCover() {
  const { whole, near, front } = cover.size;
  const { zoom, turn } = cover;
  // The radius grows by a constant factor per step, which looks like coming closer at an even speed.
  const radius = whole.radius * (near.radius / whole.radius) ** zoom;
  const y = mix(whole.y, near.y, (radius - whole.radius) / (near.radius - whole.radius));
  const step = 360 / plateCount;
  const size = PLATE * radius;
  $("round-table").style.transform = `translateY(${y.toFixed(1)}px) rotate(${(-turn * step).toFixed(3)}deg) scale(${(radius / near.radius).toFixed(4)})`;
  $("plates").style.setProperty("--names", Math.max(0, 1 - zoom * 3).toFixed(3));
  [...$("plates").children].forEach((place, index) => {
    let offset = wrap(index - turn);
    if (offset > plateCount / 2) offset -= plateCount;
    const distance = Math.abs(offset);
    // Sitting down, the front plate grows and pushes its neighbours aside.
    const angle = offset * step + zoom * 8 * Math.max(-1, Math.min(1, offset));
    const large = zoom * Math.max(0, 1 - distance);
    const scale = mix(size, front, large) / PLATE_PIXELS;
    const sin = Math.sin(angle * Math.PI / 180);
    const cos = Math.cos(angle * Math.PI / 180);
    const [plate, name] = place.children;
    plate.style.transform = `translate(${(sin * ORBIT * radius).toFixed(1)}px, ${(y - cos * ORBIT * radius).toFixed(1)}px) rotate(${(45 * sin).toFixed(2)}deg) scale(${scale.toFixed(4)})`;
    plate.style.zIndex = large > .4 ? "2" : "1";
    name.style.transform = `translate(${(sin * NAMES * radius).toFixed(1)}px, ${(y - cos * NAMES * radius).toFixed(1)}px) translate(-50%, -50%)`;
    name.style.fontSize = `${(.043 * whole.radius).toFixed(1)}px`;
  });
  $("cover-whole").style.opacity = Math.max(0, 1 - zoom * 3);
  $("cover-dish").style.opacity = Math.max(0, zoom * 3 - 2);
  $("cover-whole").hidden = zoom > .34;
  $("cover-dish").hidden = zoom < .66;
  const index = wrap(Math.round(turn));
  if (index !== cover.front) showFront(index);
}

function showFront(index) {
  cover.front = index;
  // While a dish is drawn, the names of all dishes run past, not only those on the table.
  if (cover.drawing) {
    $("cover-title").textContent = recipes[Math.floor(Math.random() * recipes.length)].title;
    return;
  }
  const recipe = recipeById.get(cover.places[index]);
  $("cover-title").textContent = recipe.title;
  $("cover-kcal").innerHTML = `一份 <b>${Math.round(recipe.nutrition.kcal)}</b> kcal，蛋白質 ${formatNumber.format(recipe.nutrition.protein)} g`;
  $("cover-intro").textContent = recipe.description;
}

function moveCover({ turn = cover.turnTarget, zoom = cover.zoomTarget }) {
  if (cover.drawing) return;
  cover.turnTarget = turn;
  cover.zoomTarget = zoom;
  if (reduceMotion) {
    Object.assign(cover, { turn, zoom });
    drawCover();
    return;
  }
  if (cover.frame) return;
  let last = performance.now();
  const step = (now) => {
    const time = Math.max(0, Math.min(50, now - last));
    last = now;
    cover.turn = mix(cover.turn, cover.turnTarget, 1 - Math.exp(-time / 120));
    cover.zoom = mix(cover.zoom, cover.zoomTarget, 1 - Math.exp(-time / 230));
    const done = Math.abs(cover.turnTarget - cover.turn) < .001 && Math.abs(cover.zoomTarget - cover.zoom) < .001;
    if (done) Object.assign(cover, { turn: cover.turnTarget, zoom: cover.zoomTarget });
    drawCover();
    cover.frame = done ? 0 : requestAnimationFrame(step);
  };
  cover.frame = requestAnimationFrame(step);
}

// ← and →: the next dish, sitting down first when the whole table is shown.
const turnBy = (steps) => moveCover({ turn: Math.round(cover.turnTarget) + steps, zoom: 1 });

function setPlace(index, id) {
  const recipe = recipeById.get(id);
  const plate = wheel.find((item) => item.id === id);
  const [button, name] = $("plates").children[index].children;
  cover.places[index] = id;
  button.dataset.recipe = id;
  button.setAttribute("aria-label", `看${recipe.title}`);
  button.innerHTML = plate ? `<img src="${escapeHtml(plate.image)}" alt="" draggable="false">` : photoTag(recipe, 'alt="" draggable="false"');
  name.textContent = recipe.title;
}

// Draws one of all dishes: the table spins and stops at it. Every dish has the same chance, but the last ones do not
// come again right away.
function drawDish() {
  if (cover.drawing) return;
  const start = Math.round(cover.turnTarget);
  const front = wrap(start);
  // Earlier guests leave, except one in front: it goes with the next draw.
  cover.guests.filter((index) => index !== front).forEach((index) => setPlace(index, wheel[index].id));
  cover.guests = cover.guests.filter((index) => index === front);
  const choices = recipes.filter(({ id }) => ![...cover.drawn, cover.places[front], wheel[front].id].includes(id));
  const { id } = choices[Math.floor(Math.random() * choices.length)];
  cover.drawn = [...cover.drawn, id].slice(-Math.min(20, Math.floor(recipes.length / 4)));
  let place = cover.places.indexOf(id);
  if (place < 0) {
    // The guest sits down on the far side of the table, which is out of sight.
    place = wrap(start + Math.floor(plateCount / 2));
    setPlace(place, id);
    cover.guests.push(place);
  }
  const from = cover.turn;
  const to = start + 2 * plateCount + wrap(place - start);
  const zoom = cover.zoom;
  clearTimeout(cover.settle);
  cancelAnimationFrame(cover.frame);
  Object.assign(cover, { frame: 0, turnTarget: to, zoomTarget: 1, drag: null });
  if (reduceMotion) {
    finishDraw();
    return;
  }
  cover.drawing = true;
  $("cover-facts").setAttribute("aria-live", "off");
  $("cover-dish").classList.remove("is-drawn");
  $("cover-dish").classList.add("is-drawing");
  const began = performance.now();
  const step = (now) => {
    const share = Math.min(1, Math.max(0, now - began) / DRAW_TIME);
    cover.turn = mix(from, to, 1 - (1 - share) ** 4);
    cover.zoom = mix(zoom, 1, 1 - (1 - Math.min(1, share * 3)) ** 3);
    drawCover();
    if (share < 1) cover.frame = requestAnimationFrame(step);
    else finishDraw();
  };
  cover.frame = requestAnimationFrame(step);
}

function finishDraw() {
  Object.assign(cover, { drawing: false, frame: 0, front: -1, turn: cover.turnTarget, zoom: 1 });
  $("cover-facts").setAttribute("aria-live", "polite");
  $("cover-dish").classList.remove("is-drawing");
  $("cover-dish").classList.add("is-drawn");
  drawCover();
  document.querySelectorAll("[data-draw]").forEach((button) => { button.textContent = "再抽一道"; });
  if (reduceMotion) return;
  $("cover-confetti").style.top = $("cover-dish").style.top;
  $("cover-confetti").innerHTML = Array.from({ length: 36 }, (_, i) => {
    const angle = Math.PI * (1.08 + .84 * Math.random());
    const far = 160 + 300 * Math.random();
    return `<i style="background:${["#f4b60d", "#b8442f", "#1b4c9b", "#fff"][i % 4]};--x:${Math.round(Math.cos(angle) * far)}px;--y:${Math.round(Math.sin(angle) * far)}px;--turn:${Math.round(720 * Math.random() - 360)}deg"></i>`;
  }).join("");
}

// The mouse wheel first sits down at the table, then turns it. It leaves the page alone when the page is already being
// scrolled past the cover or can still go up, and after one full round, so nobody gets stuck on the cover.
function turnByWheel(event) {
  if (event.ctrlKey || (!event.deltaY && !event.deltaX)) return;
  const pause = event.timeStamp - cover.wheelTime > 400;
  cover.wheelTime = event.timeStamp;
  if (pause) cover.wheelFree = event.timeStamp - cover.scrollTime < 300;
  const delta = Math.abs(event.deltaX) > Math.abs(event.deltaY) ? event.deltaX : event.deltaY;
  const steps = Math.max(-1, Math.min(1, event.deltaMode ? Math.sign(delta) : delta / 100));
  if (Math.sign(steps) !== Math.sign(cover.wheelRun)) cover.wheelRun = 0;
  if (cover.wheelFree || cover.wheelRun >= plateCount || (steps < 0 && window.scrollY > 0)) return;
  event.preventDefault();
  if (!cover.zoomTarget) {
    if (steps > 0) moveCover({ zoom: 1 });
    return;
  }
  // The gesture that sat down does not turn the table as well.
  if (cover.zoom < .7) return;
  cover.wheelRun += steps;
  moveCover({ turn: cover.turnTarget + steps });
  clearTimeout(cover.settle);
  cover.settle = setTimeout(() => moveCover({ turn: Math.round(cover.turnTarget) }), 160);
}

function dragTable(event) {
  if (event.type === "pointerdown") {
    if (!event.button) cover.drag = { x: event.clientX, from: cover.turnTarget, moved: false };
    return;
  }
  if (!cover.drag) return;
  const distance = event.clientX - cover.drag.x;
  if (event.type === "pointermove") {
    if (!cover.drag.moved && Math.abs(distance) < 8) return;
    if (!cover.drag.moved) $("cover").setPointerCapture(event.pointerId);
    cover.drag.moved = true;
    const { whole, near } = cover.size;
    const radius = mix(whole.radius, near.radius, cover.zoom) * ORBIT;
    moveCover({ turn: cover.drag.from - distance / (radius * 2 * Math.PI / plateCount) });
    return;
  }
  // The click that ends a drag must not open a dish.
  cover.dragged = cover.drag.moved;
  cover.drag = null;
  if (cover.dragged) {
    moveCover({ turn: Math.round(cover.turnTarget) });
    setTimeout(() => { cover.dragged = false; }, 0);
  }
}

// The table itself: the stripes of the market bag on its edge, begonia flowers like on old window glass between the plates.
function tableDrawing() {
  const petals = "M0 0C-30-26-26-58 0-62C26-58 30-26 0 0C26-30 58-26 62 0C58 26 26 30 0 0C30 26 26 58 0 62C-26 58-30 26 0 0C-26 30-58 26-62 0C-58-26-26-30 0 0Z";
  const around = (count, shift, content) => Array.from({ length: count }, (_, i) =>
    `<g transform="rotate(${(i + shift) * 360 / count}) translate(0 -${ORBIT * 1000 - 20})">${content}</g>`).join("");
  const stripes = [["#b8442f", 0], ["#1b4c9b", -4], ["#0a6847", -8]].map(([color, start]) =>
    `<circle r="955" fill="none" stroke="${color}" stroke-width="62" pathLength="${plateCount * 36}" stroke-dasharray="3.2 8.8" stroke-dashoffset="${start}"/>`).join("");
  return `<svg viewBox="-1000 -1000 2000 2000"><circle r="1000" fill="#f4b60d"/><circle r="992" fill="#fff"/>${stripes}
    <circle r="918" fill="#f4b60d"/><circle r="910" class="table-ring"/>
    ${around(plateCount, .5, `<path d="${petals}" fill="#fff3dc" transform="scale(1.12)"/><path d="${petals}" fill="#b8442f" transform="rotate(45) scale(.5)"/><circle r="11" fill="#f4b60d"/>
      <path d="M0-112L13-92L0-72L-13-92ZM0 112L13 92L0 72L-13 92Z" fill="#f4b60d"/>`)}
    ${around(plateCount, 0, `<path d="${petals}" fill="#f4b60d" transform="rotate(45) scale(.9)"/>`)}
    <circle r="650" fill="#f4b60d"/><circle r="643" class="table-ring"/><circle r="630" fill="#f4b60d"/><circle r="626" class="table-middle"/></svg>`;
}

const PLATE_PIXELS = 400;   // the size of a plate in the style sheet, before scaling

function showMenu() {
  $("lead").scrollIntoView({ block: "start", behavior: reduceMotion ? "auto" : "smooth" });
}

function setupCover() {
  $("dish-count").textContent = recipes.length;
  $("round-table").innerHTML = tableDrawing();
  $("plates").innerHTML = wheel.map(({ id, image }) => {
    const title = escapeHtml(recipeById.get(id).title);
    return `<div><button type="button" class="plate" data-recipe="${escapeHtml(id)}" aria-label="看${title}"><img src="${escapeHtml(image)}" alt="" draggable="false"></button><span class="plate-name" aria-hidden="true">${title}</span></div>`;
  }).join("");
  $("plates").addEventListener("click", (event) => {
    const button = event.target.closest("button[data-recipe]");
    if (!button || cover.dragged || cover.drawing) return;
    const offset = wrap(cover.places.indexOf(button.dataset.recipe) - Math.round(cover.turnTarget));
    turnBy(offset > plateCount / 2 ? offset - plateCount : offset);
    openRecipe(button.dataset.recipe);
  });
  $("cover").addEventListener("wheel", turnByWheel, { passive: false });
  $("cover").addEventListener("pointerleave", () => { cover.wheelRun = 0; });
  ["pointerdown", "pointermove", "pointerup", "pointercancel"].forEach((type) => $("cover").addEventListener(type, dragTable));
  window.addEventListener("scroll", () => { cover.scrollTime = performance.now(); }, { passive: true });
  window.addEventListener("resize", measureCover);
  $("cover").addEventListener("keydown", (event) => {
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    event.preventDefault();
    turnBy(event.key === "ArrowLeft" ? -1 : 1);
  });
  $("turn-back").addEventListener("click", () => turnBy(-1));
  $("turn-next").addEventListener("click", () => turnBy(1));
  $("cover-sit").addEventListener("click", () => moveCover({ zoom: 1 }));
  document.querySelectorAll("[data-draw]").forEach((button) => button.addEventListener("click", drawDish));
  $("cover-open").addEventListener("click", () => openRecipe(cover.places[wrap(Math.round(cover.turnTarget))]));
  $("cover-down").addEventListener("click", showMenu);
  measureCover();
}

function openClicked(event) {
  const button = event.target.closest("button[data-recipe]");
  if (button) openRecipe(button.dataset.recipe);
}

function setupBrowse() {
  $("category-tabs").innerHTML = CATEGORIES.map(([id, label]) => `<button type="button" data-category="${id}">${label}</button>`).join("");
  $("category-tabs").addEventListener("click", (event) => {
    if (event.target.dataset.category === undefined) return;
    state.category = event.target.dataset.category;
    renderBrowse();
  });
  $("sort").addEventListener("change", () => { state.sort = $("sort").value; renderBrowse(); });
}

/* ---------- wiring ---------- */

// The brand and the 「小吃圖鑑」 tab of the navigation bar: this page is already open, so only start over.
document.querySelectorAll("[data-nav-home]").forEach((link) => link.addEventListener("click", (event) => {
  event.preventDefault();
  reset();
  window.scrollTo(0, 0);
}));
$("reset-results").addEventListener("click", () => { reset(); queryInput.focus(); });
$("close-recipe").addEventListener("click", () => modal.close());
modal.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-portion]");
  if (button) updatePortions(Number(button.dataset.portion));
  const similar = event.target.closest("button[data-recipe]");
  if (similar) openRecipe(similar.dataset.recipe);
});
$("recipe-grid").addEventListener("click", openClicked);
$("text-examples").addEventListener("click", (event) => {
  const example = event.target.closest("[data-query]");
  if (!example) return;
  queryInput.value = example.dataset.query;
  form.querySelector(`input[name="target"][value="${example.dataset.target || "recipe"}"]`).checked = true;
  showLiveConditions();
  form.requestSubmit();
});
tabs.forEach((tab) => tab.addEventListener("click", () => {
  changeMode(tab.dataset.mode);
  showPhoto();
}));
$("sample-photo").addEventListener("click", () => selectPhoto(sample.image, sample.name, true));
const sampleSource = sample.photo_source;
$("sample-attribution").innerHTML = `${link(sampleSource.url, sampleSource.credit)}（${link(sampleSource.license_url, sampleSource.license)}，已裁切轉檔）`;
$("photo-pick").addEventListener("click", () => photoInput.click());
$("photo-replace").addEventListener("click", () => photoInput.click());
$("photo-clear").addEventListener("click", () => { clearPhoto(); $("photo-pick").focus(); });
photoInput.addEventListener("change", () => {
  const file = photoInput.files[0];
  photoInput.value = "";
  void pickFile(file);
});
uploadField.addEventListener("dragover", (event) => {
  event.preventDefault();
  uploadField.classList.add("is-dragging");
});
uploadField.addEventListener("dragleave", (event) => {
  if (!uploadField.contains(event.relatedTarget)) uploadField.classList.remove("is-dragging");
});
uploadField.addEventListener("drop", (event) => {
  event.preventDefault();
  uploadField.classList.remove("is-dragging");
  void pickFile(event.dataTransfer.files[0]);
});
document.addEventListener("paste", (event) => {
  const file = [...(event.clipboardData?.files || [])].find((item) => item.type.startsWith("image/"));
  if (!file) return;
  event.preventDefault();
  if (state.mode === "text") { changeMode("image"); }
  void pickFile(file);
});
queryInput.addEventListener("input", () => { setError(); showLiveConditions(); });
form.addEventListener("submit", submitSearch);
window.addEventListener("resize", moveIndicator);

// 「看食譜」 on the chat page links here with #recipe=<id>: open that recipe's detail window.
function openFromHash() {
  const match = location.hash.match(/^#recipe=([\w-]+)$/);
  if (match && recipeById.has(match[1])) openRecipe(match[1], true);
  else if (modal.open) modal.close();
}
modal.addEventListener("close", () => {
  if (!location.hash.startsWith("#recipe=")) return;
  if (dishInHistory) history.back();
  else history.replaceState(null, "", location.pathname + location.search);
});
$("recipe-detail").addEventListener("scroll", turnPlates, { passive: true });
window.addEventListener("hashchange", openFromHash);

setupCover();
setupBrowse();
renderBrowse();
moveIndicator();
openFromHash();
