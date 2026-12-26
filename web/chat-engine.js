// Browser version of chat.py for the preview mode (py app.py --preview and BIR_Final_Chat.html): the same intents,
// templates and follow-up rules, with web/conditions.js for the conditions and web/preview-search.js for the
// text search. Photos cannot be recognised here; that needs the full version (py app.py).
// Keep this file in step with chat.py: both are checked against data/chat_cases.json. The rules for the foods found on
// a bento photo ("plate" in the context) are only in chat.py; the foods of a bento can be added by name here too.
const ChatEngine = (() => {
  const QC = typeof QueryConditions !== "undefined" ? QueryConditions : require("./conditions.js");
  const PORTIONS = { small: ["小份", 0.7], medium: ["中份", 1.0], large: ["大份", 1.3] };
  const PORTION_WORDS = { 大份: "large", 大碗: "large", 小份: "small", 小碗: "small", 中份: "medium", 正常: "medium" };
  const CATEGORY_LABELS = {
    snack: "台灣特色小吃", main: "主食", dish: "台灣菜餚", soup: "湯品", "bowl-soup": "湯麵",
    pastry: "糕餅點心", "sweet-soup": "甜湯", drink: "飲料", ice: "冰品",
  };
  const CITIES = ["台北", "新北", "基隆", "桃園", "新竹", "苗栗", "台中", "彰化", "南投", "雲林", "嘉義", "台南", "高雄",
    "屏東", "宜蘭", "花蓮", "台東", "澎湖", "金門", "馬祖"];
  const DEFAULT_CITY = "台南";
  const LOW_KCAL = 550;
  const LOWER_KCAL = 0.8;
  const RESULT_CARDS = 3;
  const REMEMBER = 5;

  // The meal (see chat.py): dishes with a portion and a count, summed up from the recipes' nutrition.
  const DAILY = { kcal: 2000, protein: 60, fat: 65, carbs: 300 };
  const MEAL_ITEMS = 16;
  const RICE = "side-rice";
  const MEAL_COUNT = 20;
  const MEAL_PROTEIN = 20;
  const MEAL_KCAL = 800;
  const MEAL_ADD_RE = /吃了|喝了|點了|再加|再來|還有|還吃|還喝|加入|加到|加進|加上|記錄|加(?=[半一二兩三四五六七八九十\d])|多(?=[半一二兩三四五六七八九十\d]\s*(?:份|碗|個|顆|盤|杯|片|塊))/;
  const MEAL_THIS_RE = /(?:加入|加到|加進|記錄)(?:這|到|進|我)?.*餐|加進去|加入餐點/;
  const MEAL_REMOVE_RE = /移除|刪掉|刪除|拿掉|取消|去掉|不要|沒有?吃|沒有?喝/;
  const MEAL_CLEAR_RE = /清空|重新算|重算|從頭算/;
  const MEAL_SHOW_RE = /[這整]一?餐|總共|一共|加起來|總熱量|合計/;
  const PLATE_RE = /便當|餐盒|自助餐|合菜|分開算|每[一]?[樣道種]|各[是有]什麼|(?:裡面|裡|盤子?)有(?:什麼|哪些)|哪些菜|幾[道樣種]菜|配菜/;
  const BENTO_RE = /便當|餐盒/;
  const SIDE_ADD_RE = /吃了|喝了|點了|再加|再來|記錄|便當|餐盒|自助餐|加(?=[半一二兩三四五六七八九十\d])|(?:加入|加到|加進)(?:這|到|進|我)?.*餐/;
  const NOT_EATEN_RE = /料理|推薦|適合|想吃|想煮|想做|可以做|怎麼|找/;
  const RICE_NOTE = "便當先算一份白飯，沒吃完可以改小份。";
  const EGG_RE = /([半一二兩三四五六七八九十]|\d{1,2})\s*(?:顆|個|片|碗)(?:的|\s)*$/;
  const PLATE_HELP = "請附上便當或餐盤的照片，我會把每樣菜切開來認，估出每一樣和整份的熱量。也可以直接打「便當裡有白飯、排骨、滷蛋和高麗菜」。";
  const CORRECT_RE = /(?:其實是|應該是|不是.*?(?:而是|是))(.+)$/;
  const COUNT = "([半一二兩三四五六七八九十]|\\d{1,2})\\s*(?:份|碗|個|盤|杯|串|支|籠)";
  const PIECE_RE = /([一二兩三四五六七八九十]|\d{1,3})\s*(?:顆|粒|片|塊|隻|條)/;
  const PIECE_NOTE = "以顆、片計的先當成店家一份，不對的話可以改小份或說「半份」。";
  const COUNT_BEFORE_RE = new RegExp(COUNT + "(?:大份|大碗|小份|小碗|中份|的|\\s)*$");
  const COUNT_AFTER_RE = new RegExp("^\\s*" + COUNT + "(?=$|[，,、。.!！?？和跟與加\\s])");
  const PORTION_RE = new RegExp(Object.keys(PORTION_WORDS).join("|"));
  const WHY_RE = /為什麼|為何|怎麼會是|理由|依據|根據什麼/;
  const NEARBY_RE = /附近|哪裡(?:可以)?(?:吃|買)|哪裡有|哪邊(?:吃|買|有)|店家|餐廳|吃得到/;
  const ORDINAL_RE = /第\s*([一二三四五六七八九十\d]+)\s*(?:個|道|名|家|項)?/;
  const LOWER_KCAL_RE = /熱量(?:再|更)?(?:低|少)一?(?:點|些)|再(?:低|少)一?(?:點|些)|卡路里(?:再|更)?(?:低|少)|更低卡|更清爽/;
  const FRIED_RE = /(?:不要|不吃|不想吃|不含|別|沒有)(?:油)?炸/;
  const RELAX_RE = {
    max_minutes: /不限(?:時間|分鐘)|時間不限|不用(?:那麼|這麼)?快/,
    max_kcal: /不限熱量|熱量不限|不管熱量/,
    min_protein: /不限蛋白質|蛋白質不限/,
  };
  const REMOVE_RE = /(?:拿掉|取消|去掉|不要限制)「?([^」]+?)」?$/;
  const CUE_RE = /只要|只想要|只想|那|改成|換成|要|再|更|不要|不吃|不想吃|不含|別|不限|拿掉|取消|去掉|一點|一些|的|呢|吧|嗎|啊|喔|好了|可以|有沒有|有|呀|[，,。.!！?？、\s]/g;
  const TOPICS = [
    ["nutrition", /熱量|卡路里|大卡|營養|蛋白質|脂肪|碳水|多少卡|會胖/],
    ["steps", /怎麼做|怎麼煮|做法|步驟|食譜|如何做|教我/],
    ["ingredients", /食材|材料|需要什麼|要準備|用什麼做/],
  ];
  const TOPIC_LABELS = { nutrition: "熱量與營養", steps: "做法", ingredients: "食材", summary: "介紹" };
  const PANTRY_RE = /(?:冰箱(?:裡|里)?(?:有|剩下?)|我(?:手邊|家裡)?有|手邊有|家裡有|現有)([^。！？!?]*)/;
  const RELAX_PHRASES = [["分鐘內", "不限時間"], ["kcal", "不限熱量"], ["蛋白質", "不限蛋白質"]];

  const normalize = (text) => (text || "").normalize("NFKC").toLowerCase().replaceAll("臺", "台");
  const escapeRegex = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  // Like Python's round(): exact halves go to the even digit, so both versions show the same numbers.
  const pyRound = (value, digits = 0) => {
    const halves = value * 10 ** digits * 2;
    if (Number.isInteger(value * 4) && Number.isInteger(halves) && Math.abs(halves % 2) === 1) return 2 * Math.round(halves / 4) / 10 ** digits;
    return Number(value.toFixed(digits));
  };
  const round1 = (value) => pyRound(value, 1);
  const bold = (text) => `<b>${text}</b>`;
  const topicOf = (text) => (TOPICS.find(([, pattern]) => pattern.test(text)) || [null])[0];

  // ---------- reading the message ----------

  function recipeNames(recipe) {
    return [recipe.title, ...(recipe.aliases || []), ...(recipe.english || "").split("/")]
      .map((name) => normalize(name).trim()).filter(Boolean);
  }

  function hasName(text, name) {
    if (/^[\x00-\x7f]+$/.test(name)) return new RegExp(`(^|[^a-z])${escapeRegex(name)}($|[^a-z])`).test(text);
    return text.includes(name);
  }

  function findDish(text, recipes) {
    let best = null;
    let bestName = "";
    for (const recipe of recipes) {
      for (const name of recipeNames(recipe)) {
        if (name.length >= 2 && name.length > bestName.length && hasName(text, name)) {
          best = recipe;
          bestName = name;
        }
      }
    }
    return best;
  }

  function findDishes(text, recipes) {
    const spans = [];
    for (const recipe of recipes) {
      for (const name of recipeNames(recipe)) {
        if (name.length < 2 || !hasName(text, name)) continue;
        for (let at = text.indexOf(name); at >= 0; at = text.indexOf(name, at + name.length)) spans.push([at, at + name.length, recipe]);
      }
    }
    const chosen = [];
    spans.sort((a, b) => (a[0] - a[1]) - (b[0] - b[1]) || a[0] - b[0]).forEach((span) => {
      if (chosen.every(([start, end]) => span[1] <= start || span[0] >= end)) chosen.push(span);
    });
    return chosen.sort((a, b) => a[0] - b[0]);
  }

  const countValue = (word) => (word === "半" ? 0.5 : QC.parseNumber(word) || 1);

  function mealItems(text, recipes) {
    const dishes = findDishes(text, recipes);
    return dishes.map(([start, end, recipe], number) => {
      const before = text.slice(number ? dishes[number - 1][1] : 0, start);
      const after = text.slice(end, number + 1 < dishes.length ? dishes[number + 1][0] : text.length);
      const count = (recipe.count && before.match(EGG_RE)) || before.match(COUNT_BEFORE_RE) || after.match(COUNT_AFTER_RE);
      const size = before.split(/[，,、。和跟與]/).pop().match(PORTION_RE)
        || after.trim().match(new RegExp("^(?:" + PORTION_RE.source + ")"));
      return { id: recipe.id, portion: size ? PORTION_WORDS[size[0]] : "medium", count: count ? countValue(count[1]) : 1 };
    });
  }

  function mergeMeal(meal, items) {
    const merged = meal.map((item) => ({ ...item }));
    items.forEach((item) => {
      const same = merged.find((old) => old.id === item.id && old.portion === item.portion);
      if (same) same.count = Math.min(MEAL_COUNT, same.count + item.count);
      else if (merged.length < MEAL_ITEMS) merged.push({ ...item });
    });
    return merged;
  }

  // The foods a message about the meal can name (see eaten_foods in chat.py).
  function eatenFoods(text, meal, recipes, sides, several = false) {
    const ids = new Set(sides.map(({ id }) => id));
    return (SIDE_ADD_RE.test(text) || several || meal.some(({ id }) => ids.has(id))) && !NOT_EATEN_RE.test(text) ? [...recipes, ...sides] : recipes;
  }

  // 「不是排骨，是雞腿排」 for the foods of the meal: [the id it was, the food it is].
  function correctedFood(text, foods, known) {
    const correct = text.match(CORRECT_RE);
    const right = correct && findDish(correct[1], foods);
    if (!right) return null;
    const before = text.slice(0, correct.index + correct[0].length - correct[1].length);
    const wrong = findDishes(before, [...foods.filter(({ id }) => known.includes(id)), ...foods]).map(([, , food]) => food.id).filter((id) => known.includes(id));
    return wrong.length ? [wrong[0], right] : null;
  }

  function ingredientWords(text, recipes) {
    const found = new Map();
    for (const recipe of recipes) {
      for (const item of recipe.ingredients) {
        for (const raw of [item.name, ...(item.aliases || [])]) {
          const name = normalize(raw);
          if (name.length >= 2 && text.includes(name) && ![...found.keys()].some((other) => other !== name && other.includes(name))) {
            found.set(name, text.indexOf(name));
          }
        }
      }
    }
    const words = [...found.keys()].filter((name) => ![...found.keys()].some((other) => other !== name && other.includes(name)));
    return words.sort((a, b) => found.get(a) - found.get(b));
  }

  function cityOf(text, context) {
    return CITIES.find((city) => text.includes(city)) || context.city || DEFAULT_CITY;
  }

  function leftover(text, found) {
    [...found.spans].sort((a, b) => b[0] - a[0]).forEach(([start, end]) => { text = text.slice(0, start) + text.slice(end); });
    text = text.replace(FRIED_RE, "").replace(LOWER_KCAL_RE, "").replace(REMOVE_RE, "");
    Object.values(RELAX_RE).forEach((pattern) => { text = text.replace(pattern, ""); });
    return text.replace(CUE_RE, "");
  }

  function mergeConditions(query, extra) {
    const found = QC.parse(query || "");
    ["max_minutes", "max_kcal", "min_protein", "people"].forEach((key) => { if (extra[key]) found[key] = extra[key]; });
    (extra.remove || []).forEach((key) => { found[key] = null; });
    (extra.exclude_tags || []).forEach((tag) => { if (!found.exclude_tags.includes(tag)) found.exclude_tags.push(tag); });
    (extra.require_tags || []).forEach((tag) => {
      if (!found.require_tags.includes(tag) && !found.exclude_tags.includes(tag)) found.require_tags.push(tag);
    });
    (extra.remove_tags || []).forEach((tag) => {
      found.require_tags = found.require_tags.filter((item) => item !== tag);
      found.exclude_tags = found.exclude_tags.filter((item) => item !== tag);
    });
    found.prefer_tags = found.prefer_tags.filter((tag) => !found.exclude_tags.includes(tag));
    return found;
  }

  function refineChanges(text, found, current, context, byId) {
    const changes = {};
    ["max_minutes", "max_kcal", "min_protein", "people"].forEach((key) => { if (found[key]) changes[key] = found[key]; });
    if (found.exclude_tags.length) changes.exclude_tags = [...found.exclude_tags];
    if (found.require_tags.length) changes.require_tags = [...found.require_tags];
    if (FRIED_RE.test(text)) (changes.exclude_tags = changes.exclude_tags || []).push("炸");
    if (LOWER_KCAL_RE.test(text)) {
      const kcal = (context.results || []).filter((id) => byId.has(id)).map((id) => byId.get(id).nutrition.kcal);
      const cap = current.max_kcal || (kcal.length ? Math.max(...kcal) : LOW_KCAL);
      changes.max_kcal = Math.max(100, Math.round(cap * LOWER_KCAL / 10) * 10);
    }
    const remove = Object.entries(RELAX_RE).filter(([, pattern]) => pattern.test(text)).map(([key]) => key);
    const match = text.match(REMOVE_RE);
    if (match) {
      const label = match[1].trim();
      [["max_minutes", "分鐘"], ["max_kcal", "kcal"], ["min_protein", "蛋白質"]].forEach(([key, word]) => {
        if (label.includes(word)) remove.push(key);
      });
      [...current.require_tags, ...current.exclude_tags].forEach((tag) => {
        if (label.includes(tag)) (changes.remove_tags = changes.remove_tags || []).push(tag);
      });
    }
    if (remove.length) changes.remove = [...new Set(remove)].sort();
    return changes;
  }

  function combine(extra, changes) {
    const merged = JSON.parse(JSON.stringify(extra || {}));
    ["max_minutes", "max_kcal", "min_protein", "people"].forEach((key) => {
      if (changes[key]) {
        merged[key] = changes[key];
        merged.remove = (merged.remove || []).filter((item) => item !== key);
      }
    });
    ["exclude_tags", "require_tags", "remove_tags"].forEach((key) => {
      (changes[key] || []).forEach((tag) => {
        merged[key] = merged[key] || [];
        if (!merged[key].includes(tag)) merged[key].push(tag);
      });
    });
    (changes.remove_tags || []).forEach((tag) => {
      merged.exclude_tags = (merged.exclude_tags || []).filter((item) => item !== tag);
      merged.require_tags = (merged.require_tags || []).filter((item) => item !== tag);
    });
    (changes.remove || []).forEach((key) => {
      delete merged[key];
      merged.remove = merged.remove || [];
      if (!merged.remove.includes(key)) merged.remove.push(key);
    });
    return Object.fromEntries(Object.entries(merged).filter(([, value]) => !(value === null || value === "" || (Array.isArray(value) && !value.length))));
  }

  function searchLabels(found, words = []) {
    const labels = QC.labels(found).map((label) => (label.startsWith("冰箱食材：") ? "有：" + label.slice(5) : label));
    const named = [...found.pantry, ...words];
    found.prefer_tags.forEach((tag) => {
      if (!named.some((word) => tag.includes(word) || word.includes(tag))) labels.push(`偏好：${tag}`);
    });
    if (words.length && !found.pantry.length) labels.push("食材：" + words.join("、"));
    return labels;
  }

  function interpret(message, hasPhoto, context, recipes, sides = []) {
    const foods = [...recipes, ...sides];
    const byId = new Map(foods.map((food) => [food.id, food]));
    const text = normalize(message);
    const found = QC.parse(message || "");
    const dish = findDish(text, recipes);
    const currentId = dish ? dish.id : context.selected || null;
    const plan = {
      intent: "search", labels: [], dish: currentId, topic: null, portion: null, people: null,
      ordinal: null, query: message, extra: {}, found, words: [],
    };
    if (hasPhoto) return Object.assign(plan, { intent: "photo", dish: null });
    const meal = context.meal || [];
    const title = (id) => byId.get(id).title;
    const others = QC.labels(found).filter((label) => !label.startsWith("換算"));
    if (MEAL_CLEAR_RE.test(text)) return Object.assign(plan, { intent: "meal_clear", labels: ["清空這一餐"] });
    if (meal.some(({ id }) => id.startsWith("side-"))) {
      const change = correctedFood(text, foods, meal.map(({ id }) => id));
      if (change) {
        return Object.assign(plan, {
          intent: "meal_swap", dish: null, wrong: change[0], right: change[1].id, labels: [`更正：${title(change[0])} → ${change[1].title}`],
        });
      }
    }
    const correct = text.match(CORRECT_RE);
    const right = correct && findDish(correct[1], recipes);
    if (right) return Object.assign(plan, { intent: "correct", dish: right.id, labels: [`更正：${right.title}`] });
    if (!found.pantry.length && !PANTRY_RE.test(text)) {
      const inMeal = new Set(meal.map(({ id }) => id));
      const removed = MEAL_REMOVE_RE.test(text) ? findDishes(text, [...foods.filter(({ id }) => inMeal.has(id)), ...foods])
        .map(([, , food]) => food.id).filter((id) => inMeal.has(id)) : [];
      if (removed.length) {
        return Object.assign(plan, { intent: "meal_remove", items: removed, labels: ["拿掉：" + removed.map(title).join("、")] });
      }
      const asksSum = TOPICS[0][1].test(text) || MEAL_SHOW_RE.test(text);
      const items = mealItems(text, eatenFoods(text, meal, recipes, sides, asksSum && !others.length));
      const several = items.length > 1 && asksSum;
      const asks = NEARBY_RE.test(text) || WHY_RE.test(text) || TOPICS[1][1].test(text) || TOPICS[2][1].test(text);
      const bento = BENTO_RE.test(text) && sides.length > 0 && !NOT_EATEN_RE.test(text) && !others.length;
      if (items.length && !asks && (MEAL_ADD_RE.test(text) || several || bento)) {
        if (bento && !items.some(({ id }) => byId.get(id).group === "主食" || title(id).includes("飯"))) {
          items.unshift({ id: RICE, portion: "medium", count: 1 });
          plan.rice = true;
        }
        const last = [...items].reverse().find(({ id }) => !byId.get(id).side);
        return Object.assign(plan, {
          intent: "meal_add", items, dish: last ? last.id : null, labels: ["加入：" + items.map(({ id }) => title(id)).join("、")],
        });
      }
      if (items.length === 1 && byId.get(items[0].id).side && TOPICS[0][1].test(text) && !others.length) {
        return Object.assign(plan, { intent: "side", dish: null, items, labels: [`配菜：${title(items[0].id)}`, "問：熱量與營養"] });
      }
      if (MEAL_THIS_RE.test(text)) {
        const results = context.results || [];
        const nth = text.match(ORDINAL_RE);
        const number = nth ? QC.parseNumber(nth[1]) : null;
        const chosen = number && number <= results.length ? results[number - 1] : context.selected;
        if (byId.has(chosen)) {
          return Object.assign(plan, {
            intent: "meal_add", items: [{ id: chosen, portion: context.portion || "medium", count: 1 }], dish: chosen,
            labels: [`加入：${title(chosen)}`],
          });
        }
      }
      if (!items.length && !dish && PLATE_RE.test(text) && !NOT_EATEN_RE.test(text.replaceAll("怎麼算", "")) && !others.length) {
        return Object.assign(plan, { intent: "plate_ask", dish: null, labels: ["分開算每樣菜"] });
      }
      if (MEAL_SHOW_RE.test(text) && !dish) return Object.assign(plan, { intent: "meal", labels: ["這一餐的總和"] });
    }
    const portion = text.match(PORTION_RE);
    if (portion) {
      const key = PORTION_WORDS[portion[0]];
      return Object.assign(plan, { intent: "portion", portion: key, labels: [`${PORTIONS[key][0]} ×${PORTIONS[key][1]}`] });
    }
    if (WHY_RE.test(text)) return Object.assign(plan, { intent: "why", labels: ["排名依據"] });
    if (NEARBY_RE.test(text)) {
      const city = cityOf(text, context);
      return Object.assign(plan, { intent: "nearby", labels: [`城市：${city}`], city });
    }
    const ordinal = text.match(ORDINAL_RE);
    if (ordinal && (context.results || []).length && QC.parseNumber(ordinal[1])) {
      const number = QC.parseNumber(ordinal[1]);
      return Object.assign(plan, { intent: "ordinal", ordinal: number, labels: [`第 ${number} 個`], topic: topicOf(text) || "summary" });
    }
    if (found.people && !others.length && !found.pantry.length && currentId) {
      return Object.assign(plan, { intent: "people", people: found.people, dish: currentId, labels: [`${found.people} 人份`] });
    }
    if (typeof context.query === "string" && !dish && !found.pantry.length) {
      const current = mergeConditions(context.query, context.extra || {});
      const changes = refineChanges(text, found, current, context, byId);
      if (Object.keys(changes).length && leftover(text, found).length <= 1) {
        const extra = combine(context.extra || {}, changes);
        const merged = mergeConditions(context.query, extra);
        const words = ingredientWords(normalize(context.query), recipes);
        return Object.assign(plan, { intent: "refine", query: context.query, extra, found: merged, labels: searchLabels(merged, words), words });
      }
    }
    if (found.pantry.length || PANTRY_RE.test(text)) return Object.assign(plan, { intent: "fridge", labels: searchLabels(found) });
    const topic = topicOf(text);
    if (dish && !others.length) {
      return Object.assign(plan, {
        intent: "dish", topic: topic || "summary", people: found.people,
        labels: [`菜名：${dish.title}`, `問：${TOPIC_LABELS[topic || "summary"]}`],
      });
    }
    if (topic && !dish && byId.has(context.selected) && !others.length) {
      const selected = byId.get(context.selected);
      return Object.assign(plan, { intent: "dish", topic, labels: [`菜名：${selected.title}`, `問：${TOPIC_LABELS[topic]}`] });
    }
    // Ingredients the message excludes (「不吃牛肉」) are conditions, not ingredients to look for.
    let blanked = text;
    found.spans.forEach(([start, end]) => { blanked = blanked.slice(0, start) + " ".repeat(end - start) + blanked.slice(end); });
    const words = ingredientWords(blanked, recipes)
      .filter((word) => !found.exclude_tags.some((tag) => word.includes(tag) || tag.includes(word)));
    if (others.length || found.people || words.length) {
      return Object.assign(plan, { intent: "conditions", labels: searchLabels(found, words), words });
    }
    return Object.assign(plan, { dish: null });
  }

  // ---------- cards ----------

  function photoInfo(recipe) {
    const source = recipe.photo_source || {};
    return recipe.image ? { source_type: source.source_type || null, dataset: source.dataset || null } : null;
  }

  function portionGrams(recipe) {
    const reference = recipe.nutrition_reference;
    if (reference && reference.grams) return reference.grams;
    return (recipe.portion_rule || {}).grams || null;
  }

  // The weight of a soup counts only what is in it (「不含湯水」), so the card has to say so.
  function withoutSoup(recipe) {
    return ["soup", "bowl-soup"].includes((recipe.portion_rule || {}).category) && !recipe.nutrition_reference
      && (recipe.adjustments || []).some((note) => note.includes("不含湯水"));
  }

  function dishCard(recipe, portion = "medium") {
    const [label, factor] = PORTIONS[portion];
    const { nutrition } = recipe;
    const grams = portionGrams(recipe);
    return {
      type: "dish", id: recipe.id, title: recipe.title, image: recipe.image || null, photo: photoInfo(recipe), portion,
      portion_label: portion === "medium" ? "店家一份" : `${label}（店家一份 ×${factor}）`,
      grams: grams ? Math.round(grams * factor) : null, without_soup: withoutSoup(recipe), minutes: recipe.minutes,
      kcal: Math.round(nutrition.kcal * factor), protein: round1(nutrition.protein * factor),
      fat: round1(nutrition.fat * factor), carbs: round1(nutrition.carbs * factor),
      category: CATEGORY_LABELS[(recipe.portion_rule || {}).category] || "台灣料理",
    };
  }

  function smallCard(recipe, result = {}) {
    const card = {
      type: "small", id: recipe.id, title: recipe.title, image: recipe.image || null, photo: photoInfo(recipe),
      kcal: Math.round(recipe.nutrition.kcal), minutes: recipe.minutes,
    };
    if (result.pantry) Object.assign(card, { have: result.pantry.have, missing: result.pantry.missing });
    else if (result.signals && (result.signals.matched_ingredients || []).length) card.matched = result.signals.matched_ingredients;
    return card;
  }

  function recipeCard(recipe, people = null, portion = "medium", steps = true) {
    const count = people || 1;
    const amount = PORTIONS[portion][1] * count / recipe.servings;
    return {
      type: "recipe", id: recipe.id, title: recipe.title, minutes: recipe.minutes, people: count,
      ingredients: recipe.ingredients.filter((item) => item.nutrient_id !== "water")
        .map((item) => ({ name: item.name, grams: round1(item.grams * amount) })),
      steps: steps ? recipe.steps : null,
    };
  }

  function mealCard(meal, byId) {
    const keys = Object.keys(DAILY);
    const sum = { kcal: 0, protein: 0, fat: 0, carbs: 0 };
    const items = meal.map((item) => {
      const recipe = byId.get(item.id);
      const [label, factor] = PORTIONS[item.portion];
      const values = Object.fromEntries(keys.map((key) => [key, recipe.nutrition[key] * factor * item.count]));
      keys.forEach((key) => { sum[key] += values[key]; });
      return {
        id: recipe.id, title: recipe.title, image: recipe.image || null, portion: item.portion, portion_label: label,
        count: item.count, kcal: pyRound(values.kcal), protein: round1(values.protein), fat: round1(values.fat), carbs: round1(values.carbs),
      };
    });
    return {
      type: "meal", items,
      total: { kcal: pyRound(sum.kcal), protein: round1(sum.protein), fat: round1(sum.fat), carbs: round1(sum.carbs) },
      daily: Object.fromEntries(keys.map((key) => [key, pyRound(100 * sum[key] / DAILY[key])])),
    };
  }

  function mealAdvice(card, meal, recipes) {
    const { total, daily } = card;
    let text = `約是每日參考值的 ${daily.kcal}% 熱量、${daily.protein}% 蛋白質。`;
    let side = null;
    if (total.protein < MEAL_PROTEIN) {
      const eaten = new Set(meal.map(({ id }) => id));
      recipes.filter(({ id, nutrition }) => !eaten.has(id) && nutrition.protein >= 8 && nutrition.kcal > 0 && nutrition.kcal <= 250)
        .forEach((recipe) => {
          const ratio = ({ nutrition }) => nutrition.protein / nutrition.kcal;
          if (!side || ratio(recipe) > ratio(side)) side = recipe;
        });
      if (side) {
        text += `蛋白質偏少，可以加一份${side.title}（${pyRound(side.nutrition.kcal)} kcal、蛋白質 ${round1(side.nutrition.protein)} g）。`;
      }
    } else if (total.kcal > MEAL_KCAL) {
      const most = card.items.reduce((best, item) => (item.kcal > best.kcal ? item : best));
      text += `熱量偏高，最多的是${most.title}（${most.kcal} kcal），可以改小份或和朋友分。`;
    }
    return [text, side];
  }

  function answerMeal(answer, meal, byId, recipes, lead) {
    answer.context.meal = meal;
    if (!meal.length) {
      answer.reply = lead + "這一餐還沒有東西，可以上傳照片，或輸入「我吃了滷肉飯和貢丸湯」。";
      answer.suggestions = ["我吃了滷肉飯和貢丸湯"];
      return answer;
    }
    const card = mealCard(meal, byId);
    const [advice, side] = mealAdvice(card, meal, recipes);
    const { total } = card;
    answer.reply = `${lead}這一餐共 ${bold(total.kcal + " kcal")}，蛋白質 ${total.protein} g、脂肪 ${total.fat} g、碳水 ${total.carbs} g，${advice}`;
    answer.cards = [card];
    answer.suggestions = (side ? [`再加一份${side.title}`] : []).concat([`拿掉${card.items[card.items.length - 1].title}`, "清空這一餐"]);
    return answer;
  }

  function mapCard(recipe, city) {
    const query = `${city} ${recipe.title}`;
    return { type: "map", dish: recipe.id, city, url: "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(query), label: `在 Google 地圖搜尋「${query}」` };
  }

  // ---------- replies ----------

  function nutritionSentence(recipe, portion = "medium") {
    const card = dishCard(recipe, portion);
    const grams = card.grams ? `（約 ${card.grams} g${card.without_soup ? "，不含湯水" : ""}）` : "";
    return `${card.portion_label}${grams}約 ${card.kcal} kcal，蛋白質 ${card.protein} g、脂肪 ${card.fat} g、碳水 ${card.carbs} g。`;
  }

  function diagnose(found, recipes) {
    const options = [];
    [["max_minutes", `${found.max_minutes} 分鐘內`], ["max_kcal", `每份 ≤ ${found.max_kcal} kcal`],
      ["min_protein", `蛋白質 ≥ ${found.min_protein} g`]].forEach(([key, label]) => {
      if (found[key]) options.push([label, { ...found, [key]: null }]);
    });
    [["require_tags", "含"], ["exclude_tags", "不含"]].forEach(([bucket, prefix]) => {
      found[bucket].forEach((tag) => {
        options.push([tag === "素食" ? "素食" : prefix + tag, { ...found, [bucket]: found[bucket].filter((item) => item !== tag) }]);
      });
    });
    let best = null;
    for (const [label, relaxed] of options) {
      const count = recipes.filter((recipe) => QC.check(recipe, relaxed).passes).length;
      if (count && (!best || count > best[1])) best = [label, count];
    }
    return best;
  }

  function relaxPhrase(label) {
    const hit = RELAX_PHRASES.find(([word]) => label.includes(word));
    return hit ? hit[1] : `拿掉「${label}」`;
  }

  function searchSuggestions(found) {
    const options = [];
    if (!found.max_minutes) options.push("只要 30 分鐘內");
    options.push("熱量再低一點");
    if (!found.exclude_tags.includes("炸")) options.push("不要炸的");
    options.push("為什麼是這道？", "第二個呢");
    return options.slice(0, 4);
  }

  function explainResult(result, found) {
    const signals = result.signals || {};
    const entry = {
      kind: found.pantry.length ? "fridge" : "preview", score: Math.round(result.score * 10000) / 10000,
      name: Boolean(signals.name_match), ingredients: signals.matched_ingredients || [],
      terms: signals.matched_terms || [], conditions: result.conditions || [],
    };
    if (result.pantry) {
      entry.pantry = {
        have: result.pantry.have, missing: result.pantry.missing,
        ratio: Math.round(result.pantry.ratio * 10000) / 10000, size: found.pantry.length,
      };
    }
    return entry;
  }

  function whySentence(recipe, entry, byId) {
    const title = bold(recipe.title);
    let text;
    if (entry.kind === "fridge" && entry.pantry) {
      const { pantry } = entry;
      const total = pantry.have.length + pantry.missing.length;
      const used = pantry.size ? Math.min(pantry.have.length, pantry.size) / pantry.size : 0;
      const retrieval = (entry.score - 0.45 * pantry.ratio - 0.25 * used) / 0.3;
      text = `${title}的冰箱模式分數 ${entry.score.toFixed(2)} = 0.45 × 食材覆蓋 ${pantry.have.length}/${total}`
        + `（${pantry.ratio.toFixed(2)}）＋ 0.25 × 用到你冰箱食材的比例 ${used.toFixed(2)} ＋ 0.3 × 檢索分數 ${retrieval.toFixed(2)}。`;
    } else {
      const parts = [];
      if (entry.name) parts.push("菜名命中 +9");
      if (entry.terms.length) parts.push(`關鍵字 ${entry.terms.length} 個 ×2.5（${entry.terms.slice(0, 3).join("、")}）`);
      if (entry.ingredients.length) parts.push(`食材 ${entry.ingredients.length} 樣 ×2（${entry.ingredients.slice(0, 3).join("、")}）`);
      text = `${title}的文字比對分數 ${entry.score.toFixed(1)}：` + (parts.join("、") || "沒有直接命中的字詞") + "。";
    }
    if (entry.conditions.length) text += "條件檢查：" + entry.conditions.join("、") + "。";
    return text;
  }

  // ---------- answering ----------

  function cleanContext(context, recipes, sides = []) {
    const ids = new Set(recipes.map(({ id }) => id));
    const foods = new Set([...ids, ...sides.map(({ id }) => id)]);
    context = context && typeof context === "object" ? context : {};
    const clean = {};
    if (typeof context.query === "string") clean.query = context.query.slice(0, 400);
    if (context.extra && typeof context.extra === "object") {
      clean.extra = {};
      ["max_minutes", "max_kcal", "min_protein", "people"].forEach((key) => {
        if (Number.isInteger(context.extra[key]) && context.extra[key] > 0 && context.extra[key] < 10000) clean.extra[key] = context.extra[key];
      });
      ["exclude_tags", "require_tags", "remove_tags", "remove"].forEach((key) => {
        if (Array.isArray(context.extra[key])) clean.extra[key] = context.extra[key].filter((item) => typeof item === "string").slice(0, 10);
      });
    }
    if (Array.isArray(context.results)) clean.results = context.results.filter((id) => ids.has(id)).slice(0, REMEMBER);
    if (ids.has(context.selected)) clean.selected = context.selected;
    if (PORTIONS[context.portion]) clean.portion = context.portion;
    if (Array.isArray(context.meal)) {
      clean.meal = mergeMeal([], context.meal.filter((item) => item && foods.has(item.id) && PORTIONS[item.portion]
        && typeof item.count === "number" && item.count > 0 && item.count <= MEAL_COUNT)
        .map(({ id, portion, count }) => ({ id, portion, count })));
    }
    if (CITIES.includes(context.city)) clean.city = context.city;
    if (context.explain && typeof context.explain === "object") {
      clean.explain = Object.fromEntries(Object.entries(context.explain).filter(([id, value]) => ids.has(id) && value && typeof value === "object"));
    }
    return clean;
  }

  async function respond(message, photo, contextIn, recipes, sides = []) {
    const byId = new Map([...recipes, ...sides].map((food) => [food.id, food]));
    const context = cleanContext(contextIn, recipes, sides);
    const plan = interpret(message, Boolean(photo), context, recipes, sides);
    const { intent } = plan;
    const answer = { intent, interpreted: plan.labels, reply: "", cards: [], suggestions: [], context: { ...context } };
    const fresh = answer.context;
    const selected = plan.dish ? byId.get(plan.dish) : null;
    const portion = plan.portion || context.portion || "medium";

    if (intent === "photo") {
      answer.reply = "需要啟動完整版（py app.py）才能辨識照片。也可以直接輸入菜名或食材。";
      answer.suggestions = ["雞肉、白飯、醬油", "冰箱有雞肉和高麗菜，熱量不要太高"];
      return answer;
    }
    const names = (ids) => ids.map((id) => bold(byId.get(id).title)).join("、");
    const meal = context.meal || [];
    if (intent === "plate_ask") {
      answer.reply = PLATE_HELP;
      answer.suggestions = ["我吃了排骨便當"];
      return answer;
    }
    if (intent === "meal_clear") {
      fresh.meal = [];
      answer.reply = "已清空這一餐。";
      answer.suggestions = ["我吃了滷肉飯和貢丸湯"];
      return answer;
    }
    if (intent === "meal_add") {
      if (plan.dish) Object.assign(fresh, { selected: plan.dish, portion: plan.items.find(({ id }) => id === plan.dish).portion });
      const pieces = PIECE_RE.test(normalize(message)) && !plan.items.every(({ id }) => byId.get(id).count);
      const note = (plan.rice ? RICE_NOTE : "") + (pieces ? PIECE_NOTE : "");
      return answerMeal(answer, mergeMeal(meal, plan.items), byId, recipes, `已加入${names(plan.items.map(({ id }) => id))}。${note}`);
    }
    if (intent === "side") {
      const [item] = plan.items;
      const food = byId.get(item.id);
      const { total } = mealCard(plan.items, byId);
      answer.reply = `便當裡的${bold(food.title)}約 ${pyRound(food.grams * PORTIONS[item.portion][1] * item.count)} g、${bold(total.kcal + " kcal")}，`
        + `蛋白質 ${total.protein} g、脂肪 ${total.fat} g、碳水 ${total.carbs} g（${food.source}）。`;
      answer.suggestions = [`加一份${food.title}`];
      return answer;
    }
    if (intent === "meal_swap") {
      const changed = meal.map((item) => (item.id === plan.wrong ? { ...item, id: plan.right } : item));
      return answerMeal(answer, mergeMeal([], changed), byId, recipes, `已把${byId.get(plan.wrong).title}改成${bold(byId.get(plan.right).title)}。`);
    }
    if (intent === "meal_remove") {
      return answerMeal(answer, meal.filter(({ id }) => !plan.items.includes(id)), byId, recipes, `已拿掉${names(plan.items)}。`);
    }
    if (intent === "meal") return answerMeal(answer, meal, byId, recipes, "");
    if (intent === "correct") {
      const old = context.selected;
      Object.assign(fresh, { selected: selected.id, portion: "medium" });
      if (old !== selected.id && meal.some(({ id }) => id === old)) {
        const changed = meal.map((item) => (item.id === old ? { ...item, id: selected.id } : item));
        return answerMeal(answer, mergeMeal([], changed), byId, recipes, `已把${byId.get(old).title}改成${bold(selected.title)}。`);
      }
      answer.reply = `好，這是${bold(selected.title)}。` + nutritionSentence(selected);
      answer.cards = [dishCard(selected)];
      answer.suggestions = ["加到這一餐", "改成大份", "附近哪裡吃"];
      return answer;
    }
    if (["portion", "why", "nearby", "people"].includes(intent) && !selected) {
      answer.reply = "請先上傳照片或問一道菜，我才知道你指的是哪一道。";
      answer.suggestions = ["上傳一張照片問這是什麼", "滷肉飯熱量多少？"];
      return answer;
    }
    if (intent === "portion") {
      Object.assign(fresh, { selected: selected.id, portion });
      answer.reply = `${bold(selected.title)}改成${PORTIONS[portion][0]}：` + nutritionSentence(selected, portion);
      answer.cards = [dishCard(selected, portion)];
      answer.suggestions = Object.keys(PORTIONS).filter((key) => key !== portion).map((key) => `改成${PORTIONS[key][0]}`).slice(0, 2)
        .concat(["兩人份", "附近哪裡吃"]);
      return answer;
    }
    if (intent === "why") {
      const entry = (context.explain || {})[selected.id];
      answer.reply = entry ? whySentence(selected, entry, byId)
        : `${bold(selected.title)}是你直接問的菜，不是搜尋排出來的；上傳照片或用條件搜尋後，我可以說明排名的依據。`;
      answer.suggestions = ["附近哪裡吃", "怎麼做？", "第二個呢"];
      return answer;
    }
    if (intent === "nearby") {
      const city = plan.city || DEFAULT_CITY;
      Object.assign(fresh, { selected: selected.id, city });
      answer.reply = `可以在 Google 地圖找${city}賣${bold(selected.title)}的店：`;
      answer.cards = [mapCard(selected, city)];
      answer.suggestions = ["怎麼做？", "熱量多少？", "改成大份"];
      return answer;
    }
    if (intent === "people") {
      fresh.selected = selected.id;
      answer.reply = `${bold(selected.title)}做 ${plan.people} 人份（每人${PORTIONS[portion][0]}）需要這些食材，`
        + `每人約 ${dishCard(selected, portion).kcal} kcal：`;
      answer.cards = [recipeCard(selected, plan.people, portion, false)];
      answer.suggestions = ["怎麼做？", "改成大份", "附近哪裡吃"];
      return answer;
    }
    if (intent === "ordinal") {
      const results = context.results || [];
      if (plan.ordinal > results.length) {
        answer.reply = `上一個清單只有 ${results.length} 道菜。`;
        return answer;
      }
      const chosen = byId.get(results[plan.ordinal - 1]);
      Object.assign(fresh, { selected: chosen.id, portion: "medium" });
      answer.reply = `第 ${plan.ordinal} 個是${bold(chosen.title)}：`
        + (plan.topic === "nutrition" ? nutritionSentence(chosen) : chosen.description);
      answer.cards = [dishCard(chosen)];
      answer.suggestions = ["為什麼是這道？", "怎麼做？", "附近哪裡吃"];
      return answer;
    }
    if (intent === "dish") {
      fresh.selected = selected.id;
      const { topic } = plan;
      if (topic === "nutrition") {
        answer.reply = bold(selected.title) + nutritionSentence(selected, portion);
        answer.cards = [dishCard(selected, portion)];
      } else if (topic === "steps") {
        answer.reply = `${bold(selected.title)}的做法（約 ${selected.minutes} 分鐘，一人份食材）：`;
        answer.cards = [recipeCard(selected, plan.people, portion)];
      } else if (topic === "ingredients") {
        const count = plan.people || 1;
        answer.reply = `${bold(selected.title)} ${count} 人份的食材：`;
        answer.cards = [recipeCard(selected, count, portion, false)];
      } else if (plan.people) {
        answer.reply = `${bold(selected.title)}做 ${plan.people} 人份需要這些食材：`;
        answer.cards = [recipeCard(selected, plan.people, portion, false)];
      } else {
        const card = dishCard(selected, portion);
        answer.reply = `${bold(selected.title)}：${selected.description}店家一份約 ${card.kcal} kcal、約 ${selected.minutes} 分鐘。`;
        answer.cards = [card];
      }
      answer.suggestions = [portion !== "large" ? "改成大份" : "改成小份", "兩人份", topic === "steps" ? "熱量多少？" : "怎麼做？", "附近哪裡吃"];
      return answer;
    }

    // Searches: conditions, fridge, refine and the plain text search.
    const query = intent === "refine" ? context.query : plan.query;
    const { found } = plan;
    const response = await PreviewSearch.search({ mode: "text", target: "recipe", query, conditions: found }, recipes);
    const results = response.results.filter(({ id }) => byId.has(id));
    Object.assign(fresh, {
      query, extra: plan.extra, results: results.slice(0, REMEMBER).map(({ id }) => id),
      explain: Object.fromEntries(results.slice(0, REMEMBER).map((result) => [result.id, explainResult(result, found)])),
      portion: "medium",
    });
    delete fresh.selected;
    if (results.length) fresh.selected = results[0].id;
    answer.cards = results.slice(0, RESULT_CARDS).map((result) => smallCard(byId.get(result.id), result));
    if (intent === "search") {
      answer.reply = results.length ? "我用文字比對找到這幾道最接近的料理（預覽模式不使用語意模型）："
        : "找不到相關的料理，可以換個菜名或食材試試。";
      answer.suggestions = results.length ? ["為什麼是這道？", "第二個呢", "熱量再低一點"] : ["雞肉、白飯、醬油"];
      return answer;
    }
    if (results.length) {
      answer.reply = "我把條件解讀成：{條件}，符合的有這幾道：";
      answer.suggestions = searchSuggestions(found);
      return answer;
    }
    const best = diagnose(found, recipes);
    if (best) {
      const [label, count] = best;
      answer.reply = `我把條件解讀成：{條件}，但沒有料理同時符合。「${label}」最嚴格，拿掉它就有 ${count} 道；可以說「${relaxPhrase(label)}」放寬。`;
      answer.suggestions = [relaxPhrase(label)].concat(plan.labels
        .filter((other) => other !== label && !/^(有：|食材：|換算)/.test(other)).map(relaxPhrase).slice(0, 2));
    } else {
      answer.reply = "我把條件解讀成：{條件}，但沒有料理符合，試試少一點條件。";
      answer.suggestions = ["不限時間", "不限熱量"];
    }
    return answer;
  }

  return { interpret, respond, cleanContext, mealCard, PORTIONS };
})();

if (typeof module !== "undefined") module.exports = ChatEngine;
