const PreviewSearch = (() => {
  const referencePhotos = new Map();

  function normalized(text) {
    return text.normalize("NFKC").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();
  }

  function hasTerm(query, term) {
    const value = normalized(term);
    if (!value) return false;
    if (/^[a-z0-9 ]+$/.test(value)) return (" " + query + " ").includes(" " + value + " ");
    return query.includes(value);
  }

  // An ingredient in the query, but not 地瓜 for 「地瓜粉」 (see conditions.js).
  function namesFood(query, name) {
    return hasTerm(query, name) && (/^[a-z0-9 ]+$/.test(normalized(name)) || QueryConditions.textNamesFood(query, normalized(name)));
  }

  function longestName(query, recipe) {
    let found = "";
    for (const text of [recipe.title, recipe.english, ...recipe.aliases]) {
      const term = normalized(text);
      if (term && term.length > found.length && hasTerm(query, text)) found = term;
    }
    return found;
  }

  // Keep only the most specific dish names: for 「滷肉飯」, 滷肉飯 wins over 滷五花肉 (alias 滷肉).
  function nameMatches(query, recipes) {
    const found = recipes.map((recipe) => longestName(query, recipe));
    const matched = found.filter(Boolean);
    return found.map((term) => Boolean(term) && !matched.some((other) => other !== term && other.includes(term)));
  }

  function textScore(query, recipe, target, nameMatch, named = []) {
    const terms = target === "photo" ? recipe.visual_terms : recipe.search_terms;
    const clues = [...new Set(terms.filter((term) => namesFood(query, term)))];
    const foods = recipe.ingredients
      .filter(({ name, aliases = [], nutrient_id }) => nutrient_id !== "water" && [name, ...aliases].some((term) => namesFood(query, term)))
      .map(({ name }) => name);
    const score = (nameMatch ? 9 : 0) + clues.length * 2.5 + Math.max(foods.length, named.filter((food) => QueryConditions.hasNamedFood(recipe, food)).length) * (target === "photo" ? 1 : 2);
    return { score, signals: { name_match: nameMatch, matched_ingredients: foods, matched_terms: clues } };
  }

  function loadPhoto(source) {
    return new Promise((resolve, reject) => {
      const image = new Image();
      image.onload = () => resolve(image);
      image.onerror = () => reject(new Error("照片無法讀取，請換一張再試。"));
      image.src = source;
    });
  }

  async function describePhoto(source) {
    const image = await loadPhoto(source);
    const canvas = document.createElement("canvas");
    canvas.width = 24;
    canvas.height = 24;
    const context = canvas.getContext("2d", { willReadFrequently: true });
    const side = Math.min(image.naturalWidth, image.naturalHeight);
    context.drawImage(image, (image.naturalWidth - side) / 2, (image.naturalHeight - side) / 2,
      side, side, 0, 0, 24, 24);
    const { data } = context.getImageData(0, 0, 24, 24);
    const color = new Float32Array(64);
    const layout = new Float32Array(48);
    for (let row = 0; row < 24; row += 1) {
      for (let column = 0; column < 24; column += 1) {
        const offset = (row * 24 + column) * 4;
        const red = data[offset];
        const green = data[offset + 1];
        const blue = data[offset + 2];
        color[(red >> 6) * 16 + (green >> 6) * 4 + (blue >> 6)] += 1 / 576;
        const cell = (Math.floor(row / 6) * 4 + Math.floor(column / 6)) * 3;
        layout[cell] += red / (255 * 36);
        layout[cell + 1] += green / (255 * 36);
        layout[cell + 2] += blue / (255 * 36);
      }
    }
    return { color, layout };
  }

  function reference(image) {
    if (!referencePhotos.has(image)) {
      referencePhotos.set(image, describePhoto(image).catch((error) => {
        referencePhotos.delete(image);
        throw error;
      }));
    }
    return referencePhotos.get(image);
  }

  // Every photo of a recipe takes part (main photo, own and dataset photos); the closest one counts.
  async function photoScores(source, recipes, { allPhotos = true } = {}) {
    const query = await describePhoto(source);
    return Promise.all(recipes.map(async (recipe) => {
      if (!recipe.image) return 0;
      const images = allPhotos && recipe.photos?.length ? recipe.photos.map(({ image }) => image) : [recipe.image];
      const scores = await Promise.all(images.map(async (image) => {
        const target = await reference(image);
        const histogram = query.color.reduce((sum, value, i) => sum + Math.sqrt(value * target.color[i]), 0);
        const layoutDistance = query.layout.reduce((sum, value, i) => sum + Math.abs(value - target.layout[i]), 0) / 48;
        return histogram * 0.62 + (1 - layoutDistance) * 0.38;
      }));
      return Math.max(...scores);
    }));
  }

  function scale(values) {
    const lower = Math.min(...values);
    const upper = Math.max(...values);
    return values.map((value) => upper === lower ? 0 : (value - lower) / (upper - lower));
  }

  function ranks(values) {
    const order = values.map((value, i) => [value, i]).sort((a, b) => b[0] - a[0]);
    const result = new Array(values.length);
    order.forEach(([, i], position) => { result[i] = position + 1; });
    return result;
  }

  // A dish below this fit is not listed, but there are always at least three (see retrieval.py FIT_SHOWN).
  const FIT_SHOWN = 0.5;
  const MIN_RESULTS = 3;
  const SEARCH_LIMIT = 12;

  // conditions: already parsed (and possibly changed) conditions, used by the chat follow-ups.
  async function search({ mode, target, query, photo, conditions }, recipes) {
    const found = conditions || QueryConditions.parse(mode === "image" ? "" : query);
    // Nothing but conditions (「列出 500 kcal 以下沒有海鮮」): every dish that meets them is listed.
    const onlyConditions = mode === "text" && QueryConditions.onlyConditions(query, found);
    const terms = normalized(query);
    const names = nameMatches(terms, recipes);
    const dishNames = recipes.map((recipe) => longestName(terms, recipe)).filter((name) => name && !/^[a-z0-9 ]+$/.test(name));
    const cleaned = QueryConditions.clean(query, found);
    const foods = mode === "image" ? [] : QueryConditions.namedFoods(cleaned, QueryConditions.foodWords(recipes), dishNames);
    const text = recipes.map((recipe, index) => textScore(terms, recipe, target, names[index], foods));
    const signals = text.map(({ signals: values }) => (mode === "image" ? {} : { ...values }));
    let scores = text.map(({ score }, index) => {
      const [tags, traits] = mode === "image" ? [0, 0] : QueryConditions.preferences(recipes[index], found);
      return score + tags + traits * 2.5;
    });
    if (mode !== "text") {
      const image = await photoScores(photo, recipes);
      image.forEach((value, i) => { signals[i].image_similarity = value; });
      if (mode === "image") scores = image;
      else {
        const textRanks = ranks(scores);
        const imageRanks = ranks(image);
        signals.forEach((value, i) => Object.assign(value, { text_rank: textRanks[i], image_rank: imageRanks[i] }));
        const lexical = scale(scores);
        scores = scale(image).map((score, i) => score * 0.5 + lexical[i] * 0.5);
      }
    }
    let results = recipes.map(({ id }, i) => ({ id, score: scores[i], signals: signals[i] }));
    if (mode === "text") {
      const anyHit = results.some(({ score }) => score > 0);
      const hasConditions = QueryConditions.labels(found).length > 0;
      // With structured conditions the filter decides; otherwise keep only lexical hits.
      if (!hasConditions) results = anyHit ? results.filter(({ score }) => score > 0) : [];
    }
    results.sort((a, b) => b.score - a.score);
    results = QueryConditions.apply(results, recipes, found);
    if (found.pantry.length) {
      const top = Math.max(...results.map(({ score }) => score), 1e-9);
      results = results.map((result) => ({ ...result, fit: result.score / top }));
    } else if (!onlyConditions) {
      results = QueryConditions.fitResults(results, scores, recipes, found, foods, QueryConditions.onlyFoods(cleaned, foods));
    } else {
      results = results.map((result) => ({ ...result, fit: 1 }));  // nothing but conditions: every dish that meets them fits
    }
    const fitting = results.filter(({ fit }) => fit >= FIT_SHOWN).length;
    if (!onlyConditions) results = results.slice(0, Math.min(SEARCH_LIMIT, Math.max(MIN_RESULTS, fitting)));
    return { results, conditions: QueryConditions.labels(found), people: found.people, query };
  }

  async function similar(recipe, recipes, limit = 3) {
    if (!recipe.image) return [];
    const others = recipes.filter(({ id, image }) => id !== recipe.id && image);
    // Main photos only: comparing every photo with every other one is too slow in the browser.
    const scores = await photoScores(recipe.image, others, { allPhotos: false });
    return others
      .map(({ id }, i) => ({ id, score: scores[i] }))
      .sort((a, b) => b.score - a.score)
      .slice(0, limit);
  }

  return { search, similar, loadPhoto, photoScores };
})();
