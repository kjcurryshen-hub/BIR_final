// Mirrors conditions.py for the preview engine. Both are checked against data/condition_cases.json.
const QueryConditions = (() => {
  const LOW_KCAL = 550;
  const QUICK_MINUTES = 40;
  const HIGH_PROTEIN = 25;
  const STAPLE_HINTS = ["水", "油", "糖", "鹽", "太白粉", "胡椒", "醋", "米酒", "番茄醬", "甜辣醬", "味精", "雞粉", "五香粉", "八角"];
  const CN_DIGITS = { 零: 0, 一: 1, 二: 2, 兩: 2, 三: 3, 四: 4, 五: 5, 六: 6, 七: 7, 八: 8, 九: 9 };
  const CATEGORIES = {
    海鮮: ["海鮮", "海產", "海味"],
    豬肉: ["豬肉", "豬"],
    牛肉: ["牛肉", "牛"],
    雞肉: ["雞肉", "雞"],
    飲料: ["飲料", "飲品", "手搖", "喝的"],
    麵: ["麵食", "麵類", "吃麵"],
    飯: ["飯類", "米飯", "吃飯"],
    湯: ["湯品", "有湯"],
    點心: ["點心", "小吃"],
    甜點: ["甜點", "甜品", "甜食"],
    鴨肉: ["鴨肉", "鴨"],
    羊肉: ["羊肉", "羊"],
    炸: ["炸物", "油炸"],
  };
  const MEAT_TAGS = ["豬肉", "牛肉", "雞肉", "海鮮"];
  const REQUIRE_WORDS = ["含有", "要有", "包含", "需要有", "含"];
  const NEGATE_WORDS = ["不要", "不吃", "不含", "沒有", "不能吃", "避開", "除了"];
  const NUMBER = "(\\d+|[一二兩三四五六七八九十]{1,3})";
  const PANTRY = /(?:冰箱(?:裡|里)?(?:有|剩下?)|我(?:手邊|家裡)?有|手邊有|家裡有|現有)([^。！？!?]*)/;
  const PANTRY_SPLIT = /[、,，/和跟及與還有\s]+/;
  const PANTRY_STOP = /(?:可以|能|想|要|請|幫我|推薦|做什麼|做甚麼|煮什麼|煮甚麼|的料理|料理).*$/;

  const normalize = (text) => text.normalize("NFKC").toLowerCase();

  function parseNumber(text) {
    if (/^\d+$/.test(text)) return Number(text);
    if (text.includes("十")) {
      const [tens, ones] = text.split("十");
      if (!tens && !ones) return 10;
      return (CN_DIGITS[tens] ?? 1) * 10 + (CN_DIGITS[ones] ?? 0);
    }
    return CN_DIGITS[text] ?? null;
  }

  function parse(query) {
    const text = normalize(query);
    const found = {
      max_minutes: null, max_kcal: null, min_protein: null, people: null,
      require_tags: [], prefer_tags: [], exclude_tags: [], pantry: [], spans: [],
    };
    const mark = (match) => found.spans.push([match.index, match.index + match[0].length]);

    const timePattern = new RegExp("(?:不超過|不要超過|少於|低於|小於|在)?\\s*" + NUMBER + "\\s*分(?:鐘)?\\s*(?:以內|之內|內|以下)?", "g");
    for (const match of text.matchAll(timePattern)) {
      const minutes = parseNumber(match[1]);
      if (minutes && ("不少低小在".includes(match[0].trim()[0]) || /(以內|之內|內|以下)$/.test(match[0]))) {
        found.max_minutes = minutes;
        mark(match);
      }
    }
    if (found.max_minutes === null) {
      const match = text.match(/快速|快手|簡單|省時/);
      if (match) { found.max_minutes = QUICK_MINUTES; mark(match); }
    }

    let match = text.match(new RegExp(NUMBER + "\\s*(?:大卡|kcal|卡)\\s*(?:以內|之內|內|以下)?"));
    if (match && parseNumber(match[1])) {
      found.max_kcal = parseNumber(match[1]);
      mark(match);
    } else {
      match = text.match(/熱量(?:不要|不會|別)?太高|熱量低|低熱量|低卡|清爽|減肥|減脂|健康一點/);
      if (match) { found.max_kcal = LOW_KCAL; mark(match); }
    }

    match = text.match(/高蛋白|蛋白質(?:多|高)/);
    if (match) { found.min_protein = HIGH_PROTEIN; mark(match); }

    match = text.match(new RegExp(NUMBER + "\\s*(?:個)?人(?:份|吃|用)?"));
    if (match && parseNumber(match[1])) { found.people = Math.min(12, parseNumber(match[1])); mark(match); }

    if (/素食|吃素|不吃肉|蔬食/.test(text)) found.require_tags.push("素食");

    for (const [tag, words] of Object.entries(CATEGORIES)) {
      for (const word of words) {
        let start = text.indexOf(word);
        while (start !== -1) {
          const before = text.slice(Math.max(0, start - 4), start);
          let bucket = null;
          if (NEGATE_WORDS.some((neg) => before.endsWith(neg) || before.includes(neg))) bucket = "exclude_tags";
          else if (REQUIRE_WORDS.some((req) => before.endsWith(req))) bucket = "require_tags";
          else if (word.length >= 2) bucket = "prefer_tags";
          if (bucket && !found[bucket].includes(tag)) found[bucket].push(tag);
          start = text.indexOf(word, start + 1);
        }
      }
    }
    found.prefer_tags = found.prefer_tags.filter((tag) => !found.require_tags.includes(tag) && !found.exclude_tags.includes(tag));
    found.require_tags = found.require_tags.filter((tag) => !found.exclude_tags.includes(tag));

    // Read the ingredients on hand with the other condition phrases blanked out, so 「冰箱有雞肉，熱量不要太高」
    // does not list 「熱量不」 as an ingredient.
    let blanked = text;
    found.spans.forEach(([start, end]) => { blanked = blanked.slice(0, start) + " ".repeat(end - start) + blanked.slice(end); });
    match = blanked.match(PANTRY);
    if (match) {
      const items = match[1].replace(PANTRY_STOP, "");
      found.pantry = items.split(PANTRY_SPLIT).filter((item) => item && item !== "等" && item !== "一些");
      found.spans.push([match.index, match.index + match[0].length - match[1].length]);
    }
    return found;
  }

  function labels(found) {
    const result = [];
    if (found.max_minutes) result.push(`${found.max_minutes} 分鐘內`);
    if (found.max_kcal) result.push(`每份 ≤ ${found.max_kcal} kcal`);
    if (found.min_protein) result.push(`蛋白質 ≥ ${found.min_protein} g`);
    if (found.people) result.push(`換算 ${found.people} 人份`);
    found.require_tags.forEach((tag) => result.push(tag === "素食" ? "素食" : `含${tag}`));
    found.exclude_tags.forEach((tag) => result.push(`不含${tag}`));
    if (found.pantry.length) result.push("冰箱食材：" + found.pantry.join("、"));
    return result;
  }

  function clean(query, found) {
    let text = normalize(query);
    [...found.spans].sort((a, b) => b[0] - a[0]).forEach(([start, end]) => {
      text = text.slice(0, start) + " " + text.slice(end);
    });
    text = text.replace(/[，,、。\s]+/g, " ").trim();
    return text.length >= 2 ? text : normalize(query);
  }

  function names(item) {
    return [item.name, ...(item.aliases || [])].map(normalize);
  }

  function pantryCoverage(recipe, pantry) {
    const have = [];
    const missing = [];
    recipe.ingredients.forEach((item) => {
      if (item.nutrient_id === "water" || STAPLE_HINTS.some((hint) => item.name.includes(hint))) return;
      const matched = pantry.some((p) => names(item).some((name) => name.includes(p) || (name.length >= 2 && p.includes(name))));
      (matched ? have : missing).push(item.name);
    });
    return { have, missing };
  }

  function check(recipe, found) {
    let passes = true;
    const reasons = [];
    const { nutrition } = recipe;
    if (found.max_minutes) {
      const ok = recipe.minutes <= found.max_minutes;
      passes &&= ok;
      reasons.push(`${ok ? "✓" : "✗"} 約 ${recipe.minutes} 分鐘`);
    }
    if (found.max_kcal) {
      const ok = nutrition.kcal <= found.max_kcal;
      passes &&= ok;
      reasons.push(`${ok ? "✓" : "✗"} 每份 ${Math.round(nutrition.kcal)} kcal`);
    }
    if (found.min_protein) {
      const ok = nutrition.protein >= found.min_protein;
      passes &&= ok;
      reasons.push(`${ok ? "✓" : "✗"} 蛋白質 ${Math.round(nutrition.protein)} g`);
    }
    const tags = new Set(recipe.tags || []);
    found.require_tags.forEach((tag) => {
      const ok = tags.has(tag);
      passes &&= ok;
      reasons.push(tag === "素食" ? (ok ? "✓ 素食" : "✗ 非素食") : ok ? `✓ 含${tag}` : `✗ 不含${tag}`);
    });
    found.exclude_tags.forEach((tag) => {
      if (tags.has(tag)) { passes = false; reasons.push(`✗ 含${tag}`); }
    });
    found.prefer_tags.forEach((tag) => { if (tags.has(tag)) reasons.push(`✓ ${tag}`); });
    return { passes, reasons };
  }

  function apply(results, recipes, found) {
    const byId = new Map(recipes.map((recipe) => [recipe.id, recipe]));
    let kept = [];
    results.forEach((result) => {
      const recipe = byId.get(result.id);
      const { passes, reasons } = check(recipe, found);
      if (!passes) return;
      const next = { ...result, conditions: reasons };
      if (found.pantry.length) {
        const { have, missing } = pantryCoverage(recipe, found.pantry);
        const total = have.length + missing.length;
        next.pantry = { have, missing, ratio: total ? have.length / total : 0 };
      }
      if (found.prefer_tags.length) {
        next.score += 0.05 * (recipe.tags || []).filter((tag) => found.prefer_tags.includes(tag)).length;
      }
      kept.push(next);
    });
    if (found.pantry.length) {
      const top = Math.max(...kept.map((r) => r.score), 0) || 1;
      // Coverage first; each matched pantry item adds a little, so 3 of 6 beats 1 of 2.
      kept.forEach((r) => {
        const have = Math.min(r.pantry.have.length, found.pantry.length);
        r.score = 0.45 * r.pantry.ratio + 0.25 * have / found.pantry.length + 0.3 * r.score / top;
      });
      const withAny = kept.filter((r) => r.pantry.have.length);
      if (withAny.length) kept = withAny;
    }
    return kept.sort((a, b) => b.score - a.score);
  }

  return { parse, labels, clean, apply, check, pantryCoverage, parseNumber };
})();

if (typeof module !== "undefined") module.exports = QueryConditions;
