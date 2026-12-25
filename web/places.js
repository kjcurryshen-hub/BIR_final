// 找店家 page: which shops in 嘉義、台南 and 高雄 sell a dish, as a list and as dots on a drawn map. Without a Google key
// the shops come from the page itself (places.region_shops, best first); with one, POST /api/places adds the Google
// rating (see places.py).
const $ = (id) => document.getElementById(id);
const DATA = JSON.parse($("places-data").textContent);
const { recipes, area, area_cities: areaCities, google, open_data: openData, map: MAP } = DATA;
const recipeById = new Map(recipes.map((recipe) => [recipe.id, recipe]));
const PICKED = 20;
const state = { dish: null, city: area, near: null, request: 0, found: [], shops: [], all: false, selected: -1, wanted: null };

function escapeHtml(value) {
  const chars = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
  return String(value ?? "").replace(/[&<>"']/g, (match) => chars[match]);
}

function distanceKm(a, b) {
  const rad = Math.PI / 180;
  const h = Math.sin((b.lat - a.lat) * rad / 2) ** 2
    + Math.cos(a.lat * rad) * Math.cos(b.lat * rad) * Math.sin((b.lng - a.lng) * rad / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(h));
}

function findDish(text) {
  text = text.trim().replaceAll("臺", "台");
  return recipes.find(({ title, aliases }) => title === text || (aliases || []).includes(text)) || null;
}

function mapsUrl(shop) {
  if (shop.url && shop.url.startsWith("https://")) return shop.url;
  return "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(`${shop.name} ${shop.address}`);
}

// ---------- finding shops ----------

// The cities of the whole area (「嘉南高」), or the one city chosen.
function citiesOf(name) {
  return name === area ? areaCities : [name];
}

function openDataShops() {
  const radius = Number($("radius").value);
  return openData.shops.filter((shop) => shop.dishes.includes(state.dish.id))
    .filter((shop) => (state.near ? shop.lat && distanceKm(state.near, shop) <= radius : citiesOf(state.city).includes(shop.city)));
}

// The first PICKED shops. They are sorted best first; over several cities each city gives its best in turn, so one city
// does not fill the list.
function pick(shops) {
  if (state.all || shops.length <= PICKED) return shops;
  if (state.near || state.city !== area) return shops.slice(0, PICKED);
  const awarded = shops.filter((shop) => shop.awards);
  const cities = areaCities.map((city) => shops.filter((shop) => shop.city === city && !shop.awards));
  const chosen = new Set(awarded.slice(0, PICKED));
  for (let turn = 0; chosen.size < PICKED; turn += 1) {
    cities.forEach((list) => { if (list[turn] && chosen.size < PICKED) chosen.add(list[turn]); });
  }
  return shops.filter((shop) => chosen.has(shop));
}

async function googleShops() {
  const where = state.near ? { lat: state.near.lat, lng: state.near.lng, radius: Number($("radius").value) } : { city: state.city };
  const response = await fetch("./api/places", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ dish: state.dish.id, min_rating: Number($("rating").value), open_now: $("open-now").checked, ...where }),
  });
  const result = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(result.error || "查詢失敗，請再試一次。");
  return result.shops;
}

async function update() {
  const request = ++state.request;
  $("more-maps").hidden = !state.dish;
  if (!state.dish) {
    state.found = state.shops = [];
    render("先選一道料理。");
    return;
  }
  const query = state.near ? state.dish.title : `${state.city} ${state.dish.title}`;
  $("more-maps").href = "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(query);
  $("more-maps").textContent = `在 Google 地圖搜尋「${query}」`;
  history.replaceState(null, "", `#dish=${encodeURIComponent(state.dish.id)}&city=${encodeURIComponent(state.city)}`);
  try {
    if (google) $("places-status").textContent = "查詢中…";
    const shops = google ? await googleShops() : openDataShops();
    if (request !== state.request) return;
    state.found = shops;
    showShops();
  } catch (error) {
    if (request !== state.request) return;
    state.found = state.shops = [];
    render(error.message);
  }
}

// Google answers with 20 shops per city at most, in its own order; the open data is cut to the picked ones.
function showShops() {
  const place = state.near ? `目前位置 ${$("radius").value} 公里內` : state.city;
  const total = state.found.length;
  if (state.wanted && !state.all) state.all = !pick(state.found).some(({ name }) => name === state.wanted);
  const shops = google ? [...state.found] : [...pick(state.found)];
  if (state.near) {
    shops.forEach((shop) => { shop.distance = shop.lat ? distanceKm(state.near, shop) : null; });
    shops.sort((a, b) => (a.distance ?? 1e9) - (b.distance ?? 1e9));
  }
  state.shops = shops;
  $("amount").hidden = google || total <= PICKED;
  $("amount").textContent = state.all ? `只看精選 ${PICKED} 家` : `看全部 ${total} 家`;
  $("order-note").hidden = google || !total;
  $("order-note").textContent = state.near ? "依距離排列。" : "排列順序：必比登、500碗得獎 → 觀光署收錄 → 其他店家（資料越完整越前面）。不是評分。";
  render(!total ? `${place}沒有查到賣${state.dish.title}的店，可以${google ? "放寬評分或" : ""}換一個範圍，或直接開 Google 地圖。`
    : shops.length < total ? `${place}精選 ${shops.length} 家${state.dish.title}` : `${place}有 ${total} 家店賣${state.dish.title}`);
}

// ---------- list and map ----------

function badges(shop) {
  const names = [...(shop.awards || []), ...(shop.listed ? ["觀光署收錄"] : [])];
  return names.length ? `<p class="shop-badges">${names.map((name) => `<span class="${name === "觀光署收錄" ? "" : "is-award"}">${escapeHtml(name)}</span>`).join("")}</p>` : "";
}

function shopFacts(shop) {
  const facts = [];
  if (typeof shop.rating === "number") facts.push(`<b class="shop-rating">★ ${shop.rating.toFixed(1)}</b> ${Number(shop.reviews || 0).toLocaleString("zh-TW")} 則評論`);
  if (shop.distance !== undefined && shop.distance !== null) facts.push(`${shop.distance.toFixed(1)} 公里`);
  if (typeof shop.open === "boolean") facts.push(shop.open ? "營業中" : "休息中");
  if (shop.phone) facts.push(escapeHtml(shop.phone));
  return `${badges(shop)}<p>${escapeHtml(shop.address)}</p>${facts.length ? `<p class="shop-facts">${facts.join("<span></span>")}</p>` : ""}
    ${shop.hours ? `<p class="shop-hours">${escapeHtml(shop.hours)}</p>` : ""}
    <a href="${escapeHtml(mapsUrl(shop))}" target="_blank" rel="noopener noreferrer">看評價和路線</a>`;
}

function shopHtml(shop, index) {
  return `<li data-item="${index}"><button type="button" class="shop-name" data-shop="${index}"><i>${index + 1}</i>${escapeHtml(shop.name)}</button>
    ${shopFacts(shop)}</li>`;
}

function render(message) {
  $("places-status").textContent = message;
  closeCard();
  $("shop-list").innerHTML = state.shops.map(shopHtml).join("");
  renderAreas();
  // Coming from the page of a dish with a shop chosen there.
  const wanted = state.wanted ? state.shops.findIndex(({ name }) => name === state.wanted) : -1;
  state.wanted = null;
  if (wanted < 0) showArea();
  else selectShop(wanted, false);
}

// How many shops of the open data each city has for this dish; with Google the number is only known after asking.
function renderAreas() {
  const count = (name) => openData.shops.filter((shop) => state.dish && shop.dishes.includes(state.dish.id) && citiesOf(name).includes(shop.city)).length;
  $("area-tabs").innerHTML = [area, ...areaCities].map((name) =>
    `<button type="button" data-area="${name}" aria-pressed="${!state.near && name === state.city}">${name}${google ? "" : ` <small>${count(name)}</small>`}</button>`).join("");
}

// ---------- the drawn map ----------

// data/south_map.json: outlines in map units, 10 per kilometre (tools/make_map.py). They are drawn on a canvas, so the
// map follows the mouse on every frame. view: the map point in the middle of the canvas and the pixels per unit.
const position = ({ lat, lng }) => ({ x: (lng - MAP.projection.west) * MAP.projection.x, y: (MAP.projection.north - lat) * MAP.projection.y });
const WHOLE = { x: 90, y: 280, width: 1000, height: 1330 };
const CITY_NAMES = [["嘉義", 690, 520], ["台南", 420, 720], ["高雄", 690, 1040]];
const CLOSEST = 14;
const FONT = getComputedStyle(document.body).fontFamily;
const canvas = $("map-drawing");
const context = canvas.getContext("2d");
const view = { x: 0, y: 0, scale: 1, width: 0, height: 0 };
const motion = { frame: 0, to: null, zoom: null, slide: null };
const shapes = {};
const colors = {};
let hovered = -1;

function setupMap() {
  const land = new Path2D(MAP.counties.map(({ path }) => path).join(""));
  Object.assign(shapes, {
    land,
    borders: MAP.counties.map(({ path }) => new Path2D(path)),
    around: new Path2D(MAP.around.join("")),
    towns: areaCities.map((city) => ({ city, path: new Path2D(MAP.towns.filter((town) => town.city === city).map(({ path }) => path).join("")) })),
  });
  readColors();
  resizeMap();
  Object.assign(view, goalOf(WHOLE));
}

function readColors() {
  const style = getComputedStyle($("map"));
  ["sea", "shore", "around", "around-line", "side", "off", "land-0", "land-1", "land-2", "dot", "award", "dot-line"].forEach((name) => {
    colors[name] = style.getPropertyValue(`--${name}`).trim();
  });
}

function resizeMap() {
  const ratio = window.devicePixelRatio || 1;
  view.width = canvas.clientWidth;
  view.height = canvas.clientHeight;
  canvas.width = Math.round(view.width * ratio);
  canvas.height = Math.round(view.height * ratio);
}

const smallest = () => Math.min(view.width / WHOLE.width, view.height / WHOLE.height) * .8;
const toScreen = ({ x, y }) => ({ x: (x - view.x) * view.scale + view.width / 2, y: (y - view.y) * view.scale + view.height / 2 });

// Keep the scale in its limits and some land in the window.
function limit(next) {
  next.scale = Math.max(smallest(), Math.min(CLOSEST, next.scale));
  next.x = Math.max(WHOLE.x, Math.min(WHOLE.x + WHOLE.width, next.x));
  next.y = Math.max(WHOLE.y, Math.min(WHOLE.y + WHOLE.height, next.y));
  return next;
}

function goalOf(box) {
  return limit({ x: box.x + box.width / 2, y: box.y + box.height / 2, scale: Math.min(view.width / box.width, view.height / box.height) });
}

function drawMap() {
  const ratio = canvas.width / Math.max(1, view.width);
  const { scale } = view;
  const c = context;
  c.setTransform(1, 0, 0, 1, 0, 0);
  c.fillStyle = colors.sea;
  c.fillRect(0, 0, canvas.width, canvas.height);
  const place = (dx = 0, dy = 0) => c.setTransform(scale * ratio, 0, 0, scale * ratio,
    (view.width / 2 + (dx - view.x) * scale) * ratio, (view.height / 2 + (dy - view.y) * scale) * ratio);
  place();
  c.lineJoin = "round";
  c.strokeStyle = colors.shore;
  c.globalAlpha = .07;
  [150, 95, 45].forEach((width) => { c.lineWidth = width; c.stroke(shapes.land); });
  c.globalAlpha = 1;
  c.fillStyle = colors.around;
  c.fill(shapes.around);
  c.strokeStyle = colors["around-line"];
  c.lineWidth = 2 / scale;
  c.stroke(shapes.around);
  const edge = Math.min(17, 14 / scale);
  place(edge * .3, edge);
  c.fillStyle = colors.side;
  c.fill(shapes.land);
  place();
  shapes.towns.forEach(({ city, path }, number) => {
    c.fillStyle = state.near || citiesOf(state.city).includes(city) ? colors[`land-${number}`] : colors.off;
    c.fill(path);
    c.globalAlpha = .28;
    c.strokeStyle = "#fff";
    c.lineWidth = 1 / scale;
    c.stroke(path);
    c.globalAlpha = 1;
  });
  c.strokeStyle = "#fff";
  c.lineWidth = 2.4 / scale;
  shapes.borders.forEach((path) => c.stroke(path));
  if (state.near) {
    const { x, y } = position(state.near);
    c.beginPath();
    c.arc(x, y, Number($("radius").value) * 10, 0, 7);
    c.fillStyle = "rgba(244, 182, 13, .16)";
    c.fill();
    c.strokeStyle = "#f4b60d";
    c.lineWidth = 2 / scale;
    c.stroke();
  }
  // Names and dots keep their size on the screen.
  c.setTransform(ratio, 0, 0, ratio, 0, 0);
  c.textAlign = "center";
  c.textBaseline = "middle";
  drawNames();
  drawDots();
  if (state.selected >= 0) placeCard();
}

function drawNames() {
  const c = context;
  const near = view.scale > 1.15;
  c.font = near ? `700 13px ${FONT}` : `900 25px ${FONT}`;
  c.fillStyle = "#fff";
  c.globalAlpha = near ? .8 : .9;
  (near ? MAP.towns.map(({ name, at }) => [name, ...at]) : CITY_NAMES).forEach(([name, x, y]) => {
    const at = toScreen({ x, y });
    if (at.x > -50 && at.x < view.width + 50 && at.y > -20 && at.y < view.height + 20) c.fillText(name, at.x, at.y);
  });
  c.globalAlpha = 1;
}

const numbered = () => state.shops.length <= 60;
const dotSize = () => (numbered() ? 11 : view.scale > 2 ? 7 : 4.5);

// Hundreds of small dots are copies of one picture, which is much faster than drawing each circle.
const pictures = new Map();
function dotPicture(size, color) {
  const ratio = window.devicePixelRatio || 1;
  const key = [size, color, colors["dot-line"], ratio].join();
  if (!pictures.has(key)) {
    const picture = document.createElement("canvas");
    picture.half = size + 2;
    picture.width = picture.height = Math.ceil(picture.half * 2 * ratio);
    const c = picture.getContext("2d");
    c.scale(ratio, ratio);
    c.beginPath();
    c.arc(picture.half, picture.half, size, 0, 7);
    c.fillStyle = color;
    c.fill();
    c.strokeStyle = colors["dot-line"];
    c.lineWidth = 1.8;
    c.stroke();
    pictures.set(key, picture);
  }
  return pictures.get(key);
}

function drawDots() {
  const c = context;
  const size = dotSize();
  // The first shops lie on top; the one under the mouse and the selected one above all.
  const order = state.shops.map((_, index) => index).reverse().filter((index) => index !== hovered && index !== state.selected);
  [...order, hovered, state.selected].forEach((index) => {
    const shop = state.shops[index];
    if (!shop || typeof shop.lat !== "number") return;
    const { x, y } = toScreen(position(shop));
    if (x < -20 || x > view.width + 20 || y < -20 || y > view.height + 20) return;
    const strong = index === hovered || index === state.selected;
    if (!strong && !numbered()) {
      const picture = dotPicture(size, shop.awards ? colors.award : colors.dot);
      c.drawImage(picture, x - picture.half, y - picture.half, picture.half * 2, picture.half * 2);
      return;
    }
    c.beginPath();
    c.arc(x, y, strong ? size + 3 : size, 0, 7);
    c.fillStyle = shop.awards || strong ? colors.award : colors.dot;
    c.fill();
    c.strokeStyle = colors["dot-line"];
    c.lineWidth = strong ? 3 : 1.8;
    c.stroke();
    if (numbered()) {
      c.fillStyle = colors["dot-line"];
      c.font = `800 11px ${FONT}`;
      c.fillText(String(index + 1), x, y + .5);
    }
    if (index === hovered && index !== state.selected) {
      c.font = `900 15px ${FONT}`;
      c.lineWidth = 5;
      c.strokeStyle = "#fff";
      c.strokeText(shop.name, x, y - size - 16);
      c.fillStyle = "#15201b";
      c.fillText(shop.name, x, y - size - 16);
    }
  });
  if (state.near) {
    const { x, y } = toScreen(position(state.near));
    c.beginPath();
    c.arc(x, y, 8, 0, 7);
    c.fillStyle = "#b8442f";
    c.fill();
    c.strokeStyle = "#fff";
    c.lineWidth = 3;
    c.stroke();
  }
}

function dotAt(x, y) {
  const reach = Math.max(12, dotSize() + 4);
  let best = -1;
  let gap = reach;
  state.shops.forEach((shop, index) => {
    if (typeof shop.lat !== "number") return;
    const at = toScreen(position(shop));
    const distance = Math.hypot(at.x - x, at.y - y);
    if (distance < gap) { best = index; gap = distance; }
  });
  return best;
}

// ---------- moving the map ----------

// One loop draws the map while something moves: a flight to a place (to), the wheel (zoom) or the end of a drag (slide).
function wake() {
  if (!motion.frame) motion.frame = requestAnimationFrame(tick);
}

function tick(now) {
  motion.frame = 0;
  let moving = false;
  if (motion.to) {
    const { from, goal, start } = motion.to;
    const time = Math.min(1, Math.max(0, now - start) / 550);
    const share = 1 - (1 - time) ** 3;
    view.scale = from.scale * (goal.scale / from.scale) ** share;
    // Position follows the scale, so the goal does not swing out of the window on the way.
    const done = Math.abs(goal.scale / from.scale - 1) < .02 ? share : (1 / from.scale - 1 / view.scale) / (1 / from.scale - 1 / goal.scale);
    view.x = from.x + (goal.x - from.x) * done;
    view.y = from.y + (goal.y - from.y) * done;
    if (time < 1) moving = true;
    else motion.to = null;
  }
  if (motion.zoom) {
    const { x, y, scale } = motion.zoom;
    const next = view.scale + (scale - view.scale) * .35;
    zoomAt(x, y, Math.abs(next / scale - 1) < .003 ? scale : next);
    if (view.scale === scale) motion.zoom = null;
    else moving = true;
  }
  if (motion.slide) {
    pan(motion.slide.x, motion.slide.y);
    motion.slide.x *= .9;
    motion.slide.y *= .9;
    if (Math.hypot(motion.slide.x, motion.slide.y) < .4) motion.slide = null;
    else moving = true;
  }
  drawMap();
  if (moving) wake();
}

function stop() {
  motion.to = motion.zoom = motion.slide = null;
}

function pan(dx, dy) {
  Object.assign(view, limit({ x: view.x - dx / view.scale, y: view.y - dy / view.scale, scale: view.scale }));
}

// Change the scale and keep the map point under (x, y) where it is.
function zoomAt(x, y, scale) {
  const left = x - view.width / 2;
  const top = y - view.height / 2;
  const at = { x: view.x + left / view.scale, y: view.y + top / view.scale };
  Object.assign(view, limit({ x: at.x - left / scale, y: at.y - top / scale, scale }));
}

function zoomBy(factor, x = view.width / 2, y = view.height / 2) {
  const from = motion.zoom ? motion.zoom.scale : view.scale;
  stop();
  motion.zoom = { x, y, scale: Math.max(smallest(), Math.min(CLOSEST, from * factor)) };
  wake();
}

function moveTo(box) {
  const goal = goalOf(box);
  stop();
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) Object.assign(view, goal);
  else motion.to = { from: { ...view }, goal, start: performance.now() };
  wake();
}

function around(points, padding, side) {
  const xs = points.map(({ x }) => x);
  const ys = points.map(({ y }) => y);
  const width = Math.max(side, Math.max(...xs) - Math.min(...xs)) + padding * 2;
  const height = Math.max(side, Math.max(...ys) - Math.min(...ys)) + padding * 2;
  return { x: (Math.min(...xs) + Math.max(...xs) - width) / 2, y: (Math.min(...ys) + Math.max(...ys) - height) / 2, width, height };
}

// All of the area, or the shops of the chosen city; near a position, the circle around it.
function showArea() {
  const points = state.shops.filter(({ lat }) => typeof lat === "number").map(position);
  if (state.near) {
    const radius = Number($("radius").value) * 10;
    const { x, y } = position(state.near);
    moveTo({ x: x - radius * 1.15, y: y - radius * 1.15, width: radius * 2.3, height: radius * 2.3 });
  } else if (state.city === area || !points.length) {
    moveTo(WHOLE);
  } else {
    moveTo(around(points, 35, 120));
  }
}

// ---------- one shop ----------

function selectShop(index, fromMap) {
  const shop = state.shops[index];
  state.selected = index;
  document.querySelectorAll("#shop-list li").forEach((item) => item.classList.toggle("is-selected", Number(item.dataset.item) === index));
  if (fromMap) {
    const item = document.querySelector("#shop-list .is-selected");
    const side = document.querySelector(".places-side");
    // Only beside the map: on a phone the list is below it and scrolling would move the map away.
    if (side.scrollHeight > side.clientHeight) side.scrollTo({ top: item.offsetTop - side.offsetTop - 90, behavior: "smooth" });
  }
  const card = $("shop-card");
  card.innerHTML = `<button type="button" class="card-close" id="card-close" aria-label="關閉">×</button><h2>${escapeHtml(shop.name)}</h2>${shopFacts(shop)}`;
  card.hidden = typeof shop.lat !== "number";
  if (card.hidden) { wake(); return; }
  const { x, y } = position(shop);
  if (fromMap) {
    // Move just enough to show the whole card.
    const at = toScreen({ x, y });
    const half = card.offsetWidth / 2 + 14;
    const above = card.offsetHeight + 34;
    const dx = at.x < half ? half - at.x : at.x > view.width - half ? view.width - half - at.x : 0;
    const dy = at.y < above ? above - at.y : at.y > view.height - 24 ? view.height - 24 - at.y : 0;
    stop();
    if (dx || dy) motion.to = { from: { ...view }, goal: limit({ x: view.x - dx / view.scale, y: view.y - dy / view.scale, scale: view.scale }), start: performance.now() };
    wake();
  } else {
    // From the list: come close enough to see the streets' district, and never move back out.
    const scale = Math.max(view.scale, 3.2);
    stop();
    motion.to = { from: { ...view }, goal: limit({ x, y: y - Math.min(110, view.height / 5) / scale, scale }), start: performance.now() };
    wake();
  }
}

function placeCard() {
  const card = $("shop-card");
  const shop = state.shops[state.selected];
  if (card.hidden || !shop) return;
  const { x, y } = toScreen(position(shop));
  card.style.transform = `translate(${x.toFixed(1)}px, ${(y - 22).toFixed(1)}px) translate(-50%, -100%)`;
}

function closeCard() {
  state.selected = -1;
  hovered = -1;
  $("shop-card").hidden = true;
  document.querySelector("#shop-list .is-selected")?.classList.remove("is-selected");
  wake();
}

function chooseCity(name) {
  state.city = name;
  state.all = false;
  if (state.near) setNear(null);
  else void update();
}

// ---------- wiring ----------

function locate() {
  if (state.near) { setNear(null); return; }
  if (!navigator.geolocation) { $("places-status").textContent = "這個瀏覽器不支援定位，請改選地區。"; return; }
  $("places-status").textContent = "取得位置中…";
  navigator.geolocation.getCurrentPosition(
    ({ coords }) => setNear({ lat: coords.latitude, lng: coords.longitude }),
    () => { $("places-status").textContent = "沒有取得位置，請允許定位，或改選地區。"; },
    { timeout: 10000 });
}

function setNear(near) {
  state.near = near;
  $("near").setAttribute("aria-pressed", String(Boolean(near)));
  $("near").textContent = near ? "不用目前位置" : "用目前位置";
  $("radius-field").hidden = !near;
  void update();
}

function chooseDish(recipe) {
  state.dish = recipe;
  state.all = false;
  if (recipe) $("dish").value = recipe.title;
  void update();
}

function openFromHash() {
  const hash = new URLSearchParams(location.hash.slice(1));
  const city = hash.get("city");
  state.city = areaCities.includes(city) ? city : area;
  state.wanted = hash.get("shop");
  chooseDish(recipeById.get(hash.get("dish")) || state.dish || recipeById.get("danzai-noodles") || null);
}

$("dish-names").innerHTML = recipes.map(({ title }) => `<option value="${escapeHtml(title)}"></option>`).join("");
$("dish").addEventListener("focus", () => $("dish").select());
$("dish").addEventListener("change", () => {
  const recipe = findDish($("dish").value);
  if (recipe) chooseDish(recipe);
  else $("places-status").textContent = `圖鑑裡沒有「${$("dish").value}」，請從清單選一道。`;
});
$("places-form").addEventListener("submit", (event) => { event.preventDefault(); $("dish").blur(); });
$("area-tabs").addEventListener("click", (event) => {
  const button = event.target.closest("[data-area]");
  if (button) chooseCity(button.dataset.area);
});

// Drag with the mouse or one finger, zoom with the wheel or two fingers, as on other web maps.
const fingers = new Map();
let drag = null;
const pointOf = (event) => { const box = canvas.getBoundingClientRect(); return { x: event.clientX - box.left, y: event.clientY - box.top }; };

canvas.addEventListener("pointerdown", (event) => {
  if (event.button) return;
  canvas.setPointerCapture(event.pointerId);
  fingers.set(event.pointerId, pointOf(event));
  stop();
  drag = { start: pointOf(event), moved: fingers.size > 1, speed: { x: 0, y: 0 }, time: event.timeStamp };
});
canvas.addEventListener("pointermove", (event) => {
  const at = pointOf(event);
  const last = fingers.get(event.pointerId);
  if (!last) {
    const index = event.pointerType === "mouse" ? dotAt(at.x, at.y) : -1;
    canvas.classList.toggle("is-shop", index >= 0);
    if (index !== hovered) { hovered = index; wake(); }
    return;
  }
  if (!drag.moved && Math.hypot(at.x - drag.start.x, at.y - drag.start.y) < 5) return;
  drag.moved = true;
  canvas.classList.add("is-moving");
  if (fingers.size === 1) {
    pan(at.x - last.x, at.y - last.y);
    const time = Math.max(1, event.timeStamp - drag.time);
    drag.speed = { x: (at.x - last.x) / time * 16, y: (at.y - last.y) / time * 16 };
    drag.time = event.timeStamp;
  } else {
    const other = [...fingers].find(([id]) => id !== event.pointerId)[1];
    pan((at.x - last.x) / 2, (at.y - last.y) / 2);
    zoomAt((at.x + other.x) / 2, (at.y + other.y) / 2,
      view.scale * Math.hypot(at.x - other.x, at.y - other.y) / Math.max(1, Math.hypot(last.x - other.x, last.y - other.y)));
  }
  fingers.set(event.pointerId, at);
  wake();
});
["pointerup", "pointercancel"].forEach((name) => canvas.addEventListener(name, (event) => {
  if (!fingers.delete(event.pointerId) || fingers.size) return;
  canvas.classList.remove("is-moving");
  if (drag.moved) {
    // Let go while moving and the map slides on for a moment.
    if (event.timeStamp - drag.time < 60 && Math.hypot(drag.speed.x, drag.speed.y) > 2) { motion.slide = drag.speed; wake(); }
    return;
  }
  const at = pointOf(event);
  const index = name === "pointerup" ? dotAt(at.x, at.y) : -1;
  if (index >= 0) selectShop(index, true);
  else if (state.selected >= 0) closeCard();
}));
canvas.addEventListener("pointerleave", () => { if (hovered >= 0) { hovered = -1; wake(); } });
canvas.addEventListener("dblclick", (event) => { const at = pointOf(event); if (dotAt(at.x, at.y) < 0) zoomBy(2, at.x, at.y); });
$("map").addEventListener("wheel", (event) => {
  event.preventDefault();
  const at = pointOf(event);
  const lines = event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? 400 : 1;
  const step = Math.max(-240, Math.min(240, event.deltaY * lines));
  zoomBy(Math.exp(-step * (event.ctrlKey ? .01 : .0022)), at.x, at.y);
}, { passive: false });
canvas.addEventListener("keydown", (event) => {
  const moves = { ArrowLeft: [80, 0], ArrowRight: [-80, 0], ArrowUp: [0, 80], ArrowDown: [0, -80] };
  if (moves[event.key]) { stop(); pan(...moves[event.key]); wake(); }
  else if (event.key === "+" || event.key === "=") zoomBy(1.6);
  else if (event.key === "-") zoomBy(1 / 1.6);
  else return;
  event.preventDefault();
});
document.addEventListener("keydown", (event) => { if (event.key === "Escape" && state.selected >= 0) closeCard(); });
$("shop-card").addEventListener("click", (event) => { if (event.target.closest(".card-close")) closeCard(); });
$("amount").addEventListener("click", () => { state.all = !state.all; showShops(); });
$("map-in").addEventListener("click", () => zoomBy(1.8));
$("map-out").addEventListener("click", () => zoomBy(1 / 1.8));
$("map-all").addEventListener("click", () => moveTo(WHOLE));
new ResizeObserver(() => { resizeMap(); Object.assign(view, limit({ ...view })); drawMap(); }).observe(canvas);
new MutationObserver(() => { readColors(); wake(); }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
$("near").addEventListener("click", locate);
["radius", "rating", "open-now"].forEach((id) => $(id).addEventListener("change", () => void update()));
$("shop-list").addEventListener("click", (event) => {
  const button = event.target.closest("[data-shop]");
  if (button) selectShop(Number(button.dataset.shop), false);
});
window.addEventListener("hashchange", openFromHash);

if (!google) {
  $("rating").disabled = true;
  $("open-now").disabled = true;
  $("rating-note").hidden = false;
  $("rating-note").textContent = "評分和營業中需要 Google 地圖金鑰（設定方式見 README）。沒有金鑰時可點「看評價和路線」到 Google 地圖看評分。";
}
$("places-source").textContent = `地圖：${MAP.source}。` + (google ? "店家與評分來自 Google 地圖。"
  : openData.shops.length ? `店家來自${openData.sources.map(({ name, updated }) => `${name}（${updated}）`).join("、")}，只收錄店名或介紹提到這道菜的店，有些可能已經歇業，出發前請先查。` : "還沒有店家資料，請先用上面的 Google 地圖連結。");
setupMap();
openFromHash();
