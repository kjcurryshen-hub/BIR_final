// Mirrors conditions.py for the preview engine. Both are checked against data/condition_cases.json.
const QueryConditions = (() => {
  const LOW_KCAL = 550;
  const QUICK_MINUTES = 40;
  const HIGH_PROTEIN = 25;
  const STAPLE_HINTS = ["水", "油", "糖", "鹽", "太白粉", "地瓜粉", "胡椒", "醋", "米酒", "番茄醬", "甜辣醬", "味精", "雞粉", "五香粉", "八角",
    "高湯", "大骨湯"];
  // Foods whose name contains one of the words above (油條, 油豆腐, 水餃皮) still count as food.
  const STAPLE_EXCEPTIONS = /油(?:條|豆腐|炸豆腐皮|菜|麵)|水餃|棉花糖|豆漿|鮮奶油/;
  const CN_DIGITS = { 零: 0, 一: 1, 二: 2, 兩: 2, 三: 3, 四: 4, 五: 5, 六: 6, 七: 7, 八: 8, 九: 9 };
  const CATEGORIES = {
    海鮮: ["海鮮", "海產", "海味"],
    豬肉: ["豬肉", "豬"],
    牛肉: ["牛肉", "牛"],
    雞肉: ["雞肉", "雞"],
    飲料: ["飲料", "飲品", "手搖", "喝的"],
    麵: ["麵食", "麵類", "麵條", "吃麵"],
    飯: ["飯類", "米飯", "吃飯"],
    湯: ["湯品", "有湯"],
    點心: ["點心", "小吃"],
    甜點: ["甜點", "甜品", "甜食"],
    鴨肉: ["鴨肉", "鴨"],
    羊肉: ["羊肉", "羊"],
    炸: ["炸物", "油炸"],
  };
  // Words that begin with a one-character category word but mean something else (「不要雞蛋」 is not 「不要雞」).
  const CATEGORY_IGNORE = /雞蛋|鴨蛋|牛奶|牛油|牛軋|牛蒡|牛番茄|雞粉|鴨血|麵包|麵粉|麵糊|麵團|麵糰|麵皮|麵衣|湯汁|湯匙|湯圓|湯包/g;
  const MEAT_TAGS = ["豬肉", "牛肉", "雞肉", "海鮮", "鴨肉", "羊肉"];
  // Taste, cooking and occasion words (conditions.py TRAITS). Which recipe has which trait comes with the recipes.
  const TRAITS = {
    辣: /辣|spicy/,
    烤: /烤|grilled|roasted/,
    炸: /炸|deep.fried|fried snack/,
    蒸: /蒸|steamed/,
    滷: /滷|魯味/,
    涼拌: /涼拌|冷盤|冷菜/,
    酥脆: /酥脆|脆脆|香酥|crispy/,
    甜: /甜|dessert|sweet/,
    湯: /湯|soup/,
    冰涼: /冰涼|冰的|涼的|涼涼|消暑|解渴|退火|夏天|天氣(?:很|好|太)?熱/,
    暖身: /冬天|天氣(?:很|好|太)?冷|暖身|暖胃|熱熱的|熱湯|寒流|下雨|雨天|熱食|熱呼呼|熱騰騰|(?:想|要|來|吃|喝|點)(?:吃|喝|點|些|個|碗)*熱的/,
    早餐: /早餐|早上|早點|breakfast/,
    宵夜: /宵夜|消夜|半夜|深夜|晚上肚子/,
    清淡: /清淡|不油膩|不要太油|不油/,
    進補: /進補|補身|滋補|藥膳|坐月子|補冬/,
    伴手禮: /伴手禮|送禮|禮盒|名產/,
    蔬菜: /蔬菜|青菜|吃菜|vegetable/,
  };
  // Somebody who asks for something warm does not want a cold drink, and the other way round.
  const OPPOSITES = { 暖身: "冰涼", 冰涼: "暖身" };
  // 「不要辣」 moves dishes with chili down, 「高蛋白」 moves dishes with more protein up (conditions.py preferences).
  const CHILI = /辣椒|辣油|香辣醬|蒜蓉辣醬|朝天椒|小米椒/;
  const CHILI_GRAMS = 1, PROTEIN_STEP = 10, PROTEIN_TRAITS = 2;
  // 「鹹的點心」 leaves out the sweet dishes, unless the sentence asks for something sweet as well.
  const SALTY = /鹹的|鹹點|鹹食|鹹味|鹹口味|吃鹹/;
  const TRAIT_IGNORE = /甜不辣|甜辣醬?|甜麵醬|辣椒醬|炸醬|酸甜|鮮甜|清甜|湯圓|湯包|湯種|湯汁|湯匙|鍋貼|sweet potato/g;
  const TRAIT_NEGATE = /(?:不要|不想吃|不能吃|不敢吃|不吃|不喝|沒有|避開|不會|不|(?<!特)別|(?<!不)怕)(太)?$/;
  // Category words that count only after a refusal (「不吃麵」); 「麵」 alone is in too many dish names.
  const REFUSED_KINDS = { 麵: ["麵"], 飯: ["飯"] };
  // Phrases that ask for a kind of dish (「不吃牛肉的麵」、「清淡的湯」).
  const KIND_PHRASES = { 麵: ["的麵", "湯麵", "拌麵"], 飯: ["的飯", "有飯"], 湯: ["的湯", "喝湯", "湯的"] };
  // Ingredients people ask to leave out (conditions.py AVOID): the words they type and the ingredient names.
  const AVOID = {
    花生: [/(?:花生)/, /花生/], 蛋: [/(?:雞蛋|蛋)/, /蛋/],
    奶: [/(?:牛奶|鮮奶|奶製品|乳製品|乳糖|奶)/, /奶|煉乳|起司/], 芝麻: [/(?:芝麻)/, /芝麻|麻油|香油|胡麻/],
    香菜: [/(?:香菜|芫荽)/, /香菜/], 洋蔥: [/(?:洋蔥)/, /洋蔥/], 蔥: [/(?:青蔥|蔥花|蔥)/, /^蔥|[^洋]蔥/],
    蒜: [/(?:大蒜|蒜頭|蒜)/, /蒜/], 薑: [/(?:生薑|薑)/, /薑/], 九層塔: [/(?:九層塔|羅勒)/, /九層塔|羅勒/],
    韭菜: [/(?:韭菜)/, /韭/], 芹菜: [/(?:芹菜)/, /芹菜/], 菇: [/(?:香菇|菇類|菇)/, /菇/],
    紅蘿蔔: [/(?:紅蘿蔔|胡蘿蔔)/, /紅蘿蔔/], 番茄: [/(?:番茄|蕃茄)/, /番茄/], 苦瓜: [/(?:苦瓜)/, /苦瓜/],
    茄子: [/(?:茄子)/, /茄子/], 青椒: [/(?:青椒)/, /青椒/], 芋頭: [/(?:芋頭)/, /芋[頭圓]/],
    地瓜: [/(?:地瓜|番薯)/, /地瓜$/], 豆腐: [/(?:豆腐)/, /豆腐/], 蝦: [/(?:蝦子|蝦仁|蝦)/, /蝦/],
    蛤蜊: [/(?:蛤蜊|蛤蠣)/, /蛤/], 蚵仔: [/(?:蚵仔|牡蠣|蚵)/, /蚵/], 魷魚: [/(?:魷魚)/, /魷魚/],
    魚: [/(?:魚)/, /^魚|[^魷]魚/], 內臟: [/(?:內臟)/, /大腸|小腸|肥腸|肝|胗|鴨血/], 鴨血: [/(?:鴨血)/, /鴨血/],
    酒: [/(?:酒精|酒)/, /酒/], 味精: [/(?:味精)/, /味精|雞粉|鰹魚粉/],
    海鮮: [/(?:海鮮|海產|海味)/, /蝦|魚(?!膠)|沙茶|蛤|蚵|魷|花枝|[小中]卷|鎖管|透抽|章魚|干貝|瑤柱|蟹|海參/],
  };
  const AVOID_START = /(?:不要|不想|不能|不敢|不愛|不吃|不喝|不含|不加|不放|沒有|避開|除了|別|去掉)(?:加|放|有|含|吃|喝|用|太多|任何)*|對/g;
  const AVOID_NEXT = /^(?:、|和|跟|及|或|與|還有)/;
  const AVOID_END = /^(?:$|[\s、,，。.!！?？;；的和跟及或與但且也類多要能有]|還有|料理|過敏|可以)/;
  // 「有沒有雞肉料理」 asks for chicken: the 「沒有」 inside a question is no refusal.
  const QUESTION = /有沒有|要不要|能不能|會不會|可不可以/g;
  const REQUIRE_WORDS = ["含有", "要有", "包含", "需要有", "含"];
  const NUMBER = "(\\d+|[一二兩三四五六七八九十]{1,3})";
  // A time counts as a limit with 「以內」 (or 「不超過」 before it), or when it says how long the cooking takes.
  const WITHIN = /以內|之內|內|以下/;
  const READY = /^\s*就?(?:可以|可|能夠|能)?(?:做|煮|完成|上桌|搞定|解決)/;
  // 「30 分鐘內可以解決」: these words belong to the limit and say nothing about the food.
  const DONE = /^\s*就?(?:可以|可|能夠|能)?(?:做好|煮好|完成|上桌|搞定|解決)/;
  const PANTRY = /(?:冰箱(?:裡|里)?只?(?:有|剩下?)|我(?:手邊|家裡)?只?有|手邊只?有|家裡只?有|現有)([^。！？!?]*)/;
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

  // Foods and categories named right after a refusal, with the part of the text: [[name, start, end], ...].
  function refusedFoods(text) {
    const foods = [];
    const kinds = text.replace(CATEGORY_IGNORE, (word) => " ".repeat(word.length));
    for (const start of text.matchAll(AVOID_START)) {
      let position = start.index + start[0].length;
      if (start[0] === "對" && !text.slice(position, position + 14).includes("過敏")) continue;
      for (;;) {
        const rest = text.slice(position);
        let best = null;
        for (const [food, [typed]] of Object.entries(AVOID)) {
          const hit = rest.match(typed);
          if (hit && hit.index === 0 && AVOID_END.test(rest.slice(hit[0].length)) && (!best || hit[0].length > best[1])) best = [food, hit[0].length];
        }
        for (const [tag, words] of Object.entries(CATEGORIES)) {
          for (const word of [...words, ...(REFUSED_KINDS[tag] || [])]) {
            if (kinds.startsWith(word, position) && (!REFUSED_KINDS[tag] || AVOID_END.test(rest.slice(word.length)))
              && (!best || word.length > best[1])) best = [tag, word.length];
          }
        }
        if (!best) break;
        const end = position + best[1];
        foods.push([best[0], start.index, end + (text.startsWith("過敏", end) ? 2 : 0)]);
        const next = text.slice(end).match(AVOID_NEXT);
        if (!next) break;
        position = end + next[0].length;
      }
    }
    return foods;
  }

  const hasFood = (recipe, food) => recipe.ingredients.some((item) => AVOID[food][1].test(item.name));

  function parse(query) {
    const text = normalize(query).replace(QUESTION, (word) => (word === "有沒有" ? "有" : "").padEnd(word.length));
    const found = {
      max_minutes: null, max_kcal: null, min_protein: null, people: null,
      require_tags: [], prefer_tags: [], exclude_tags: [],
      prefer_traits: [], exclude_traits: [], pantry: [], spans: [],
    };
    const mark = (match) => found.spans.push([match.index, match.index + match[0].length]);

    const timePattern = new RegExp("(?:不超過|不要超過|少於|低於|小於|在)?\\s*(?:" + NUMBER + "\\s*分(?:鐘)?|(半|" + NUMBER.slice(1, -1)
      + ")\\s*個?(半)?\\s*小時(半)?)\\s*(?:以內|之內|內|以下)?", "g");
    for (const match of text.matchAll(timePattern)) {
      const [, short, hours, ...halves] = match;
      let minutes = parseNumber(short || "");
      if (hours) minutes = hours === "半" ? 30 : 60 * (parseNumber(hours) || 0) + 30 * halves.slice(0, 2).some(Boolean);
      if (minutes && ("不少低小在".includes(match[0].trim()[0]) || WITHIN.test(match[0]) || READY.test(text.slice(match.index + match[0].length)))) {
        found.max_minutes = minutes;
        const end = match.index + match[0].length;
        found.spans.push([match.index, end + (text.slice(end).match(DONE)?.[0].length || 0)]);
      }
    }
    if (found.max_minutes === null) {
      const match = text.match(/快速|快手|簡單|省時/);
      if (match) { found.max_minutes = QUICK_MINUTES; mark(match); }
    }

    let match = text.match(new RegExp("(?:不超過|不要超過|少於|低於|小於)?\\s*" + NUMBER + "\\s*(?:大卡|kcal|卡)(?!\\s*以上)\\s*(?:以內|之內|內|以下)?"));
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

    if (/素食|吃素|不吃肉|蔬食|全素|純素|素菜|素的|(?:沒有|不要|不含|無)肉(?![片絲燥羹圓排鬆末骨包粽丸醬桂])/.test(text)) found.require_tags.push("素食");

    const refused = refusedFoods(text);
    const kinds = text.replace(CATEGORY_IGNORE, (word) => " ".repeat(word.length));
    for (const [tag, words] of Object.entries(CATEGORIES)) {
      for (const word of [...words, ...(KIND_PHRASES[tag] || [])]) {
        let start = kinds.indexOf(word);
        while (start !== -1) {
          const before = kinds.slice(Math.max(0, start - 4), start);
          let bucket = null;
          if (refused.some(([, from, to]) => from <= start && start < to)) bucket = null;
          else if (REQUIRE_WORDS.some((req) => before.endsWith(req))) bucket = "require_tags";
          else if (word.length >= 2) bucket = "prefer_tags";
          if (bucket && !found[bucket].includes(tag)) found[bucket].push(tag);
          start = kinds.indexOf(word, start + 1);
        }
      }
    }
    refused.forEach(([food, start, end]) => {
      if (!found.exclude_tags.includes(food)) found.exclude_tags.push(food);
      if (found.spans.length && found.spans[found.spans.length - 1][0] === start) found.spans.pop();
      found.spans.push([start, end]);
    });
    found.prefer_tags = found.prefer_tags.filter((tag) => !found.require_tags.includes(tag) && !found.exclude_tags.includes(tag));
    found.require_tags = found.require_tags.filter((tag) => !found.exclude_tags.includes(tag));

    const plain = text.replace(TRAIT_IGNORE, (word) => " ".repeat(word.length));
    for (const [trait, words] of Object.entries(TRAITS)) {
      const hit = plain.match(words);
      if (!hit || found.exclude_tags.includes(trait)) continue;
      const refused = plain.slice(Math.max(0, hit.index - 4), hit.index).match(TRAIT_NEGATE);
      // 「不要太甜」 still allows sweet dishes; 「不要太辣」 means not hot.
      if (refused?.[1] && trait !== "辣") continue;
      // The refusal is no part of the food (「不要辣的湯」 is a soup).
      if (refused && !found.spans.some(([start, end]) => start <= hit.index && hit.index < end)) {
        found.spans.push([hit.index - refused[0].length, hit.index + hit[0].length]);
      }
      found[refused ? "exclude_traits" : "prefer_traits"].push(trait);
    }
    match = plain.match(SALTY);
    if (match && !plain.includes("甜") && !TRAIT_NEGATE.test(plain.slice(Math.max(0, match.index - 4), match.index))) found.exclude_traits.push("甜");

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
    found.exclude_traits.forEach((trait) => result.push(`不要${trait}`));
    if (found.pantry.length) result.push("冰箱食材：" + found.pantry.join("、"));
    return result;
  }

  // One character that is a food of its own; other single characters left over (「我」) say nothing.
  const FOOD_CHARACTERS = "湯麵飯粥茶蛋魚蝦雞豬牛羊鴨冰";

  function withoutConditions(query, found) {
    let text = normalize(query);
    [...found.spans].sort((a, b) => b[0] - a[0]).forEach(([start, end]) => {
      text = text.slice(0, start) + " " + text.slice(end);
    });
    return text;
  }

  function clean(query, found) {
    const text = withoutConditions(query, found).replace(/[，,、。\s]+/g, " ").replace(/(?:^| )的(?=\S|$)/g, " ").trim();  // 「500 大卡以下的湯」 leaves 「的湯」
    return text.length >= 2 || (text && FOOD_CHARACTERS.includes(text)) ? text : normalize(query);
  }

  // What is left of a text that only says how a dish must be, once the conditions are taken out (「推薦不要辣的」).
  const FOOD_FILLER = /[\s、,，。.!！?？]|有|加|含|和|跟|與|及|或|用|包|想吃|想喝|我|要|的|做|料理|菜|小吃|食物|東西|點心|可以/g;
  const CONDITION_FILLER = new RegExp(FOOD_FILLER.source + "|吃|喝|想|找|推薦|適合|什麼|甚麼|台灣|一道|幾道|一些|午餐|晚餐|正餐|幫|請|給|嗎|呢|好|列出來|列出|列|顯示|告訴|介紹|查|搜尋|看看|看|所有|全部|哪些|哪|每一道|都|能|來|道|種|而且|並且|同時|也", "g");
  const VEGETARIAN = /素食|吃素|不吃肉|蔬食|全素|純素|素菜|素的|(?:沒有|不要|不含|無)肉/g;

  // The text names no dish, food or taste, only what a dish must keep to (「素食」, 「不要辣」, 「30 分鐘內」).
  function onlyConditions(query, found) {
    // 「小吃」 is what the whole catalogue is about, not a kind of dish.
    const kinds = found.prefer_tags.filter((tag) => tag !== "點心" || !query.includes("小吃"));
    if (kinds.length || found.prefer_traits.length || found.pantry.length || found.require_tags.some((tag) => tag !== "素食")) return false;
    if (!found.spans.length && !found.require_tags.length && !found.exclude_traits.length) return false;
    return !withoutConditions(query, found).replace(VEGETARIAN, "").replace(new RegExp(SALTY.source, "g"), "").replace(CONDITION_FILLER, "");
  }

  function names(item) {
    return [item.name, ...(item.aliases || [])].map(normalize);
  }

  function isStaple(item) {
    // Seasonings and water: most kitchens have them, so they are neither "have" nor "missing".
    if (item.nutrient_id === "water") return true;
    return STAPLE_HINTS.some((hint) => item.name.includes(hint)) && !STAPLE_EXCEPTIONS.test(item.name);
  }

  // Foods the text names (「有蛋 有蚵仔」), as in conditions.py. One character (蛋) counts only where a word begins and ends.
  const FOOD_START = /(?:^|[\s、,，有加含和跟與及或用包放配是吃想])$/;
  const NOT_ONE_FOOD = ["海鮮", "內臟", "酒", "味精"];
  const KIND_TAGS = ["麵", "飯", "湯", "甜點", "飲料"];

  // Every ingredient name of the recipes that is a food (no seasonings), longest first.
  function foodWords(recipes) {
    const words = new Set(recipes.flatMap(({ ingredients }) => ingredients.filter((item) => !isStaple(item)).flatMap(names)));
    return [...words].filter((word) => /^[一-鿿]{2,}$/.test(word)).sort((a, b) => b.length - a.length || (a < b ? -1 : 1));
  }

  // Another food made of the one before it (「花生粉」, 「豆腐乳」), as in conditions.py.
  const PRODUCT = "(?:粉|乳|皮(?!蛋)|油(?![條炸麵菜飯豆])|醬|漿)";
  const PRODUCT_START = new RegExp("^" + PRODUCT);

  function namedFoods(query, words, dishNames = []) {
    let text = normalize(query);
    [...dishNames].sort((a, b) => b.length - a.length).forEach((name) => { text = text.split(name).join("#".repeat(name.length)); });
    const foods = [];
    for (let position = 0; position < text.length;) {
      const rest = text.slice(position);
      let best = null;
      for (const [food, [typed]] of Object.entries(AVOID)) {
        const hit = NOT_ONE_FOOD.includes(food) ? null : rest.match(typed);
        if (hit && hit.index === 0 && (!best || hit[0].length > best[1])
          && (hit[0].length >= 2 || (FOOD_START.test(text.slice(0, position)) && AVOID_END.test(rest.slice(1))))) best = [food, hit[0].length];
      }
      const word = words.find((item) => rest.startsWith(item));
      if (word && (!best || word.length > best[1])) best = [word, word.length];
      if (best && best[1] >= 2 && PRODUCT_START.test(rest.slice(best[1]))) best = [rest.slice(0, best[1] + 1), best[1] + 1];
      if (best && !foods.includes(best[0])) foods.push(best[0]);
      position += best ? best[1] : 1;
    }
    return foods;
  }

  // The text is nothing but a list of foods (「有番茄和蛋」), no description of a dish.
  function onlyFoods(query, foods) {
    let text = normalize(query);
    foods.forEach((food) => { text = AVOID[food] ? text.replace(new RegExp(AVOID[food][0].source, "g"), "") : text.split(food).join(""); });
    return foods.length > 0 && !text.replace(FOOD_FILLER, "");
  }

  // Different foods with similar names, as in conditions.py: 地瓜粉 is no 地瓜 and 臭豆腐 no 豆腐, but 嫩豆腐 and 玉米粒 are kinds
  // and cuts of the food.
  const OTHER_FOODS = ["臭豆腐", "杏仁豆腐", "魷魚", "章魚", "墨魚", "玉米", "糯米粉", "在來米粉", "玉米粉", "紅蘿蔔", "胡蘿蔔", "鮮奶油", "小白菜"];
  const CUTS = /^(?:片|絲|丁|塊|粒|碎|末|泥|茸|糜|仁|段|節|卷|柳|肚|排|頭|子|籽|肉|茶葉|茶湯|罐頭)*$/;
  const OTHER_NAMES = { 蛤蜊: ["文蛤"], 蚵仔: ["鮮蚵"] };

  function hideOtherFoods(text, food) {
    return OTHER_FOODS.filter((other) => other !== food && other.includes(food))
      .reduce((rest, other) => rest.split(other).join("#".repeat(other.length)), text);
  }

  function sameFood(food, name) {
    const text = hideOtherFoods(name, food);
    const at = text.indexOf(food);
    return at >= 0 && CUTS.test(text.slice(at + food.length));
  }

  function textNamesFood(text, food) {
    return new RegExp(food.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + `(?!${PRODUCT})`).test(hideOtherFoods(text, food));
  }

  // The dish has the food in its name, search words, meat tags or ingredients (「虱目魚」 counts for 「虱目魚肚」).
  function hasNamedFood(recipe, food) {
    const texts = [recipe.title, ...(recipe.search_terms || [])];
    const all = recipe.ingredients.flatMap(names);
    if (MEAT_TAGS.some((tag) => food.includes(tag) && (recipe.tags || []).includes(tag))) return true;
    if (food.length === 1) return [...texts, ...all].some((text) => AVOID[food][1].test(text));
    const words = AVOID[food] ? AVOID[food][0].source.slice(3, -1).split("|").filter((word) => word.length >= 2) : [food];
    words.push(...(OTHER_NAMES[food] || []));
    return words.some((word) => texts.some((text) => textNamesFood(text, word))
      || all.some((name) => sameFood(word, name) || (name.length >= 2 && sameFood(name, word))));
  }

  // How well the results fit, 0 to 1, as retrieval.fit_results: the median score counts as 0, the best dish as 1, and a
  // dish without the foods, the meat, the kind of dish or the tastes that the text names keeps only a part.
  const MISSING_FOOD = 0.4;
  const MISSING_KIND = 0.4;
  const MISSING_TRAIT = 0.8;

  function fitResults(results, scores, recipes, found, foods, foodsOnly) {
    const byId = new Map(recipes.map((recipe) => [recipe.id, recipe]));
    const sorted = [...scores].sort((a, b) => a - b);
    const base = (sorted[Math.floor((sorted.length - 1) / 2)] + sorted[Math.ceil((sorted.length - 1) / 2)]) / 2;
    const share = (wanted, has, least) => (wanted.length ? least + (1 - least) * wanted.filter(has).length / wanted.length : 1);
    const rows = results.map((result) => {
      const recipe = byId.get(result.id);
      const tags = recipe.tags || [];
      const food = result.signals?.name_match ? 1 : share(foods, (item) => hasNamedFood(recipe, item), MISSING_FOOD);
      const other = result.signals?.name_match ? 1 : [MEAT_TAGS, KIND_TAGS].reduce((product, group) =>
        product * share(found.prefer_tags.filter((tag) => group.includes(tag)), (tag) => tags.includes(tag), MISSING_KIND),
      share(found.prefer_traits, (trait) => (recipe.traits || []).includes(trait), MISSING_TRAIT));
      return { result, raw: Math.max(0, result.score - base), food, other };
    });
    const lead = ({ raw, food }) => raw * (foodsOnly ? food : 1);
    const has = ({ raw, food }) => !foodsOnly || (food > MISSING_FOOD && raw > 0);
    const first = rows.reduce((best, row) => (best && (has(best) - has(row) || lead(best) - lead(row)) >= 0 ? best : row), null);
    if (!first || lead(first) <= 0) return results.map((result) => ({ ...result, fit: 0 }));
    rows.forEach((row) => { row.fit = row === first ? 1 : Math.min(1, row.raw * row.food * row.other / lead(first)); });
    // A plain list of foods: the dishes with none of them come last (地瓜粥 is no answer to 「地瓜粉」).
    const without = (row) => foodsOnly && row.food <= MISSING_FOOD && first.food > MISSING_FOOD;
    const lowest = Math.min(MISSING_FOOD, ...rows.filter((row) => !without(row)).map(({ fit }) => fit));
    rows.filter(without).forEach((row) => { row.fit = Math.min(row.fit, lowest); });
    return rows.sort((a, b) => (b === first) - (a === first) || without(a) - without(b) || b.fit - a.fit).map(({ result, fit }) => ({ ...result, fit }));
  }

  // Whether a food of the fridge can be used as the ingredient `name`, as pantry_match in conditions.py.
  const POULTRY = { 雞: /雞(?!蛋)/, 鴨: /鴨(?!皮蛋)/ };

  function pantryMatch(food, name) {
    if (food === name) return true;
    if (POULTRY[food]) return POULTRY[food].test(name);
    if (food.length === 1 && AVOID[food]) return AVOID[food][1].test(name);
    return (name.includes(food) && textNamesFood(name, food)) || (name.length >= 2 && food.includes(name) && textNamesFood(food, name));
  }

  function pantryCoverage(recipe, pantry) {
    const have = [];
    const missing = [];
    recipe.ingredients.forEach((item) => {
      if (isStaple(item)) return;
      const matched = pantry.some((food) => names(item).some((name) => pantryMatch(food, name)));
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
      if (tags.has(tag) || (AVOID[tag] && hasFood(recipe, tag))) { passes = false; reasons.push(`✗ 含${tag}`); }
    });
    found.prefer_tags.forEach((tag) => { if (tags.has(tag)) reasons.push(`✓ ${tag}`); });
    const traits = recipe.traits || [];
    found.exclude_traits.forEach((trait) => {
      if (traits.includes(trait)) { passes = false; reasons.push(`✗ ${trait}`); }
    });
    found.prefer_traits.forEach((trait) => {
      if (traits.includes(trait) && !found.prefer_tags.includes(trait) && !found.require_tags.includes(trait)) reasons.push(`✓ ${trait}`);
    });
    return { passes, reasons };
  }

  // How many preferred tags and traits of the query the recipe has. They only move a recipe up the list; a trait that is
  // the opposite of a preferred one moves it down. Chili (「不要辣」) and protein (「高蛋白」) count like traits.
  function preferences(recipe, found) {
    let traits = recipe.traits || [];
    // 「湯」 alone means a savoury soup: a sweet one (紅豆湯) has the trait, but gets no point for it.
    if (found.prefer_traits.includes("湯") && !found.prefer_traits.some((trait) => trait === "甜" || trait === "冰涼") && traits.includes("甜")) {
      traits = traits.filter((trait) => trait !== "湯");
    }
    let score = found.prefer_traits.reduce((sum, trait) => sum + traits.includes(trait) - traits.includes(OPPOSITES[trait]), 0);
    if (found.exclude_traits.includes("辣")) {
      score -= recipe.ingredients.some((item) => CHILI.test(item.name) && item.grams / recipe.servings >= CHILI_GRAMS);
    }
    if (found.min_protein) {
      score += Math.min(PROTEIN_TRAITS, Math.max(0, (recipe.nutrition.protein - found.min_protein) / PROTEIN_STEP));
    }
    return [(recipe.tags || []).filter((tag) => found.prefer_tags.includes(tag)).length, score];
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

  return { parse, labels, clean, onlyConditions, apply, check, preferences, pantryCoverage, parseNumber, foodWords, namedFoods, onlyFoods, hasNamedFood, textNamesFood, fitResults };
})();

if (typeof module !== "undefined") module.exports = QueryConditions;
