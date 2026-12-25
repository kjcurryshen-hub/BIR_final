const $ = (id) => document.getElementById(id);
const { recipes, engine, sample, hero } = JSON.parse($("app-data").textContent);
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
const DAILY = { kcal: 2000, protein: 60, fat: 65, carbs: 300 };

const state = {
  mode: "text",
  photo: null,
  photoRequest: 0,
  searchRequest: null,
  recipe: null,
  portions: 0,
  people: null,
  heroIndex: 0,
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
    return `<span class="photo-placeholder" aria-hidden="true"><b>${escapeHtml(recipe.title.slice(0, 1))}</b><small>尚無照片</small></span>`;
  }
  return `<img src="${escapeHtml(recipe.image)}" ${attrs} style="object-position:${escapeHtml(recipe.photo_position)}">`;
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
        <span class="card-kcal">每份約 ${formatNumber.format(recipe.nutrition.kcal)} kcal</span>
        ${extra}
      </span>
    </button>`;
}

function renderBrowse() {
  $("results-title").textContent = "瀏覽食譜";
  $("result-count").textContent = `${recipes.length} 道料理`;
  $("reset-results").hidden = true;
  $("applied-conditions").hidden = true;
  $("empty-state").hidden = true;
  $("recipe-grid").classList.remove("is-results");
  // Dishes with photos first, so the first screen is not full of placeholders.
  const ordered = [...recipes.filter(({ image }) => image), ...recipes.filter(({ image }) => !image)];
  $("recipe-grid").innerHTML = ordered.map((recipe, i) => cardHtml(recipe, i)).join("");
}

// A photo of food the database does not have (data/unknown_labels.json): only the closest dishes, as a reference.
const REFERENCE_RESULTS = 3;

function renderResults(response, mode, target) {
  const unknown = mode === "image" ? response.unknown : null;
  let results = response.results.filter(({ id }) => recipeById.has(id));
  if (unknown) results = results.slice(0, REFERENCE_RESULTS);
  state.people = response.people || null;
  $("results-title").textContent = "搜尋結果";
  $("result-count").textContent = `${results.length} 道料理${unknown ? "（僅供參考）" : ""}`;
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
  const top = Math.max(...results.map(({ score }) => score), 1e-9);
  $("recipe-grid").classList.add("is-results");
  $("recipe-grid").innerHTML = results.map((result, i) => {
    const recipe = recipeById.get(result.id);
    const relative = Math.max(0.04, Math.min(1, result.score / top));
    const extra = `
      <span class="match-meter" title="相對於第一名的分數">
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
      if (window.innerWidth < 650) $("results-title").scrollIntoView({ block: "start" });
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
      : "<p>這道菜還沒有照片，無法比較外觀。執行 <code>py tools/fetch_photos.py --clip</code> 下載照片後就會出現。</p>");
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
  if (!source) return "這道菜還沒有照片，可執行 py tools/fetch_photos.py 從維基共享資源下載，或用 py tools/import_dataset.py 匯入資料集照片。";
  if (source.source_type === "dataset") {
    return `照片來源：${link(source.url, source.dataset)}（${escapeHtml(source.license || "學術使用")}，已縮放轉檔）。`;
  }
  if (source.source_type === "own") return "照片為本專案自行拍攝。";
  return `照片 ${link(source.url, source.credit)}（${link(source.license_url, source.license)}，已縮放轉檔，部分裁切）。`;
}

function openRecipe(id) {
  const recipe = recipeById.get(id);
  if (!recipe) return;
  state.recipe = recipe;
  state.portions = state.people || recipe.servings;
  const photo = photoCredit(recipe);
  const datasetPhoto = recipe.photo_source?.source_type === "dataset"
    ? `<p><small>照片來源：${escapeHtml(recipe.photo_source.dataset)}（學術使用）</small></p>` : "";
  const ref = recipe.nutrition_reference;
  const nutritionNote = ref
    ? `熱量採食藥署市售成品樣本「${escapeHtml(ref.sample)}」× 店家份量 ${escapeHtml(ref.portion)}（約 ${ref.grams} g）；用食材加總估算則是每份約 ${formatNumber.format(recipe.nutrition_ingredients.kcal)} kcal。`
    : `熱量依食材重量與店家份量（一份約 ${recipe.portion_rule ? recipe.portion_rule.grams : "—"} g）換算。`;
  const dataset = recipe.source.dataset ? `（資料集 ${link(recipe.source.dataset_url, recipe.source.dataset)}）` : "";
  $("recipe-detail").innerHTML = `
    <div class="detail-intro">
      ${photoTag(recipe, `alt="${escapeHtml(recipe.title)}"`)}
      <div class="detail-summary">
        <p class="detail-tags">${(recipe.tags || []).map((tag) => `<span>${escapeHtml(tag)}</span>`).join("")}</p>
        <h2 id="recipe-title">${escapeHtml(recipe.title)}</h2>
        <p>${escapeHtml(recipe.description)}</p>
        <p class="time">約 ${recipe.minutes} 分鐘 · 依店家份量約 ${recipe.servings} 份</p>
        ${datasetPhoto}
      </div>
    </div>
    <div class="detail-body">
      <section aria-label="每人份預估營養" class="nutrition-panel">
        <h3>每人份預估營養</h3>
        <p class="nutrition-note">${nutritionNote}</p>
        <div class="nutrition-layout">
          ${macroDonut(recipe.nutrition)}
          ${dailyBars(recipe.nutrition)}
        </div>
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
  if (!modal.open) modal.showModal();
  $("recipe-detail").scrollTop = 0;
  countUp($("recipe-detail"));
  void fillSimilar(recipe);
}

function updatePortions(change) {
  state.portions = Math.min(12, Math.max(1, state.portions + change));
  $("portions").textContent = `${state.portions} 人份`;
  $("ingredient-rows").innerHTML = ingredientRows(state.recipe, state.portions);
  modal.querySelector('[data-portion="-1"]').disabled = state.portions === 1;
  modal.querySelector('[data-portion="1"]').disabled = state.portions === 12;
}

/* ---------- hero, theme and motion ---------- */

function setupHero() {
  const slides = [hero.id, ...recipes.filter(({ image, photo_source: source }) => image && source?.source_type !== "dataset")
    .map(({ id }) => id).filter((id) => id !== hero.id)]
    .map((id) => recipeById.get(id)).filter(Boolean).slice(0, 12);
  $("hero-slides").innerHTML = slides.map((recipe, i) => `
    <img src="${escapeHtml(recipe.id === hero.id ? hero.image : recipe.image)}" alt="" class="${i === 0 ? "is-active" : ""}"
      style="object-position:${escapeHtml(recipe.photo_position)}" ${i === 0 ? 'fetchpriority="high"' : 'loading="lazy"'}>`).join("");
  $("hero-dots").innerHTML = slides.map((_, i) => `<i class="${i === 0 ? "is-active" : ""}"></i>`).join("");
  const show = (index) => {
    state.heroIndex = index;
    const recipe = slides[index];
    $("hero-caption").textContent = recipe.title;
    $("hero-recipe").setAttribute("aria-label", `查看${recipe.title}食譜`);
    $("hero-slides").querySelectorAll("img").forEach((img, i) => img.classList.toggle("is-active", i === index));
    $("hero-dots").querySelectorAll("i").forEach((dot, i) => dot.classList.toggle("is-active", i === index));
  };
  show(0);
  $("hero-recipe").addEventListener("click", () => openRecipe(slides[state.heroIndex].id));
  if (!reduceMotion && slides.length > 1) {
    setInterval(() => {
      if (!document.hidden && !modal.open) show((state.heroIndex + 1) % slides.length);
    }, 4200);
  }
  const ingredients = new Set(recipes.flatMap((recipe) => recipe.ingredients.map(({ nutrient_id }) => nutrient_id)));
  $("hero-stats").innerHTML = [
    [recipes.length, "道小吃"],
    [ingredients.size, "種食材"],
    [3, "種搜尋方式"],
  ].map(([value, label]) => `<div><dt>${label}</dt><dd data-count="${value}">0</dd></div>`).join("");
  countUp($("hero-stats"));
}

function setupTheme() {
  let saved = null;
  try { saved = localStorage.getItem("bir-theme"); } catch { /* file:// or private mode */ }
  const apply = (night) => {
    document.documentElement.dataset.theme = night ? "night" : "day";
    $("theme-toggle").setAttribute("aria-pressed", String(night));
  };
  apply(saved === "night");
  $("theme-toggle").addEventListener("click", () => {
    const night = document.documentElement.dataset.theme !== "night";
    apply(night);
    try { localStorage.setItem("bir-theme", night ? "night" : "day"); } catch { /* ignore */ }
  });
}

function setupTilt() {
  if (reduceMotion || !window.matchMedia("(pointer: fine)").matches) return;
  const grid = $("recipe-grid");
  grid.addEventListener("pointermove", (event) => {
    const card = event.target.closest(".recipe-card:not(.skeleton)");
    if (!card) return;
    const box = card.getBoundingClientRect();
    card.style.setProperty("--rx", `${((event.clientY - box.top) / box.height - 0.5) * -5}deg`);
    card.style.setProperty("--ry", `${((event.clientX - box.left) / box.width - 0.5) * 6}deg`);
    card.style.setProperty("--mx", `${((event.clientX - box.left) / box.width) * 100}%`);
    card.style.setProperty("--my", `${((event.clientY - box.top) / box.height) * 100}%`);
  });
  grid.addEventListener("pointerout", (event) => {
    const card = event.target.closest(".recipe-card");
    if (card && !card.contains(event.relatedTarget)) {
      card.style.removeProperty("--rx");
      card.style.removeProperty("--ry");
    }
  });
}

/* ---------- wiring ---------- */

$("engine-text").textContent = engine === "clip" ? "CLIP 搜尋" : "互動預覽";
$("engine-label").classList.toggle("is-live", engine === "clip");
$("engine-label").title = engine === "clip"
  ? "使用多語 CLIP 向量搜尋"
  : "以文字比對和照片外觀特徵試用介面";
$("browse-home").addEventListener("click", (event) => {
  event.preventDefault();
  reset();
  window.scrollTo(0, 0);
});
$("reset-results").addEventListener("click", () => { reset(); queryInput.focus(); });
$("close-recipe").addEventListener("click", () => modal.close());
modal.addEventListener("click", (event) => {
  if (event.target === modal) modal.close();
  const button = event.target.closest("button[data-portion]");
  if (button) updatePortions(Number(button.dataset.portion));
  const similar = event.target.closest("button[data-recipe]");
  if (similar) openRecipe(similar.dataset.recipe);
});
$("recipe-grid").addEventListener("click", (event) => {
  const button = event.target.closest("button[data-recipe]");
  if (button) openRecipe(button.dataset.recipe);
});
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
  if (match && recipeById.has(match[1])) openRecipe(match[1]);
}
modal.addEventListener("close", () => {
  if (location.hash.startsWith("#recipe=")) history.replaceState(null, "", location.pathname + location.search);
});
window.addEventListener("hashchange", openFromHash);

setupTheme();
setupHero();
setupTilt();
renderBrowse();
moveIndicator();
openFromHash();
