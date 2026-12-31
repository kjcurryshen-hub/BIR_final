# CLIP embedding (encoders.py: openai-clip or chinese-clip), cosine similarity, hybrid rank fusion and explanations.

import base64
import hashlib
import json
import re
import tempfile
import threading
import unicodedata
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

import catalog
from catalog import ROOT, photo_file
from conditions import (KIND_TAGS, MEAT_TAGS, apply_conditions, condition_labels, embedded_text, food_words, has_named_food,
                        named_foods, only_conditions, only_foods, parse_conditions, preferences, same_food, text_names_food)
from encoders import load_config, make_encoder, make_text_encoder

# Vector caches: <model>-<fingerprint>.npz, so another model or other recipes and photos build a new index.
CACHE_DIR = ROOT / ".clip-index"
# Vectors of the photos that are in the repository (tools/save_vectors.py), so a new computer does not have to encode
# every photo at the first start.
SAVED_VECTORS = "photo_vectors.npz"
IMAGE_FORMATS = ("JPEG", "PNG", "WEBP")
MAX_PIXELS = 24_000_000
SEARCH_LIMIT = 12


def read_photo(source):
    if isinstance(source, Image.Image):
        return source.convert("RGB")
    if isinstance(source, str):
        prefix, _, data = source.partition(",")
        if prefix not in ("data:image/jpeg;base64", "data:image/png;base64", "data:image/webp;base64"):
            raise ValueError("請上傳 JPG、PNG 或 WebP 照片。")
        try:
            source = BytesIO(base64.b64decode(data, validate=True))
        except ValueError as error:
            raise ValueError("照片資料無法解碼。") from error

    try:
        with Image.open(source, formats=IMAGE_FORMATS) as photo:
            if photo.width * photo.height > MAX_PIXELS:
                raise ValueError("照片解析度太高，請縮小照片後再試。")
            return ImageOps.exif_transpose(photo).convert("RGB")
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as error:
        raise ValueError("照片無法讀取，請換一張 JPG、PNG 或 WebP。") from error


def recipe_text(recipe):
    ingredients = [item["name"] for item in recipe["ingredients"]]
    return unicodedata.normalize("NFKC", "。".join((
        recipe["title"],
        recipe["english"],
        recipe["description"],
        "食材 " + "、".join(ingredients),
        "；".join(recipe["search_terms"]),
    )))


def recipe_sentence(recipe):
    # The recipe as the text-only model reads it: names, description, ingredients and what it is known for.
    return unicodedata.normalize("NFKC", "。".join((
        recipe["title"],
        "、".join(recipe.get("aliases", [])),
        recipe["description"],
        "食材：" + "、".join(item["name"] for item in recipe["ingredients"]),
        "特色：" + "、".join([*recipe["search_terms"], *recipe.get("tags", [])]),
    )))


def normalize_query(text):
    return re.sub(r"[^\w]+", " ", unicodedata.normalize("NFKC", text).casefold()).strip()


def has_term(query, terms):
    for text in terms:
        term = normalize_query(text)
        if not term:
            continue
        if term.isascii():
            if f" {term} " in f" {query} ":
                return True
        elif term in query:
            return True
    return False


# Text search score (see search_score). Set on one half of the queries of data/search_queries.json and checked on the
# other half (py evaluate.py --text).
NAME_BONUS = 0.22         # the query contains the dish name
INGREDIENT_BONUS = 0.03   # per ingredient in the query, at most three
TERM_BONUS = 0.08         # per search word of the recipe in the query (「宵夜」、「台南」), at most two
TAG_BONUS = 0.1           # per preferred tag (「海鮮」、「點心」)
TRAIT_BONUS = 0.08        # per preferred trait (「辣」、「早餐」), see conditions.TRAITS
WORD_BONUS = 0.08         # the query is one food word (「芋頭」、「有花生的」): see word_bonus
ENGLISH_BONUS = 0.2       # times the share of the English words of the query that are in the English dish name
SENTENCE_WEIGHT = 0.5     # weight of the text-only model next to CLIP
RECIPE_WEIGHT = 0.5       # 「料理照片」 search: weight of the recipe score next to the similarity of text and photo


def longest_name_match(query, recipe):
    # Longest dish name or alias of the recipe found in the normalized query ("" if none).
    found = ""
    for text in [recipe["title"], recipe["english"], *recipe["aliases"]]:
        term = normalize_query(text)
        if term and len(term) > len(found) and has_term(query, [text]):
            found = term
    return found


def name_matches(query, recipes):
    # Which recipes name-match the query, keeping only the most specific names.
    # A recipe whose matched name sits inside a longer name matched by another recipe
    # loses its name match: for 「滷肉飯」, 滷肉飯 wins over 滷五花肉 (alias 滷肉).
    found = [longest_name_match(query, recipe) for recipe in recipes]
    matched = {term for term in found if term}
    return [bool(term) and not any(term != other and term in other for other in matched) for term in found]


def recipe_matches(query, recipe, exact_name=None):
    # Return (dish name matched, matched ingredient names) for a normalized query.
    if exact_name is None:
        exact_name = bool(longest_name_match(query, recipe))
    ingredients = [
        item["name"] for item in recipe["ingredients"]
        if item["nutrient_id"] != "water" and has_ingredient(query, [item["name"], *item.get("aliases", [])])
    ]
    return exact_name, ingredients


def has_ingredient(query, names):
    # 「豬肉」 also finds 「豬肉片」. A one-character name (雞) counts only as a word of its own, not inside 雞蛋.
    words = query.split()
    for text in names:
        name = normalize_query(text)
        if len(name) < 2:
            if name and name in words:
                return True
        elif name.isascii():
            if has_term(query, [text]):
                return True
        elif text_names_food(query, name) or (2 <= len(query) <= 3 and not query.isascii() and same_food(query, name)):
            return True
    return False


def matched_terms(query, recipe):
    # Search words of the recipe that the query contains, but not 地瓜 for 「地瓜粉」.
    return [term for term in recipe["search_terms"] if len(term) >= 2 and has_term(query, [term])
            and (term.isascii() or text_names_food(query, normalize_query(term)))]


ENGLISH_SKIP = frozenset("a an and the with of in on for to or not over from by is it taiwanese taiwan style dish food "
                         "something some".split())


def english_words(text):
    # Lower-case English words without endings, so 「eggs」 finds 「egg」 and 「fried」 finds 「fry」.
    words = set()
    for word in re.findall(r"[a-z]+", unicodedata.normalize("NFKC", text).casefold()):
        if word in ENGLISH_SKIP or len(word) < 3:
            continue
        for ending in ("es", "s", "ed"):
            if word.endswith(ending) and not word.endswith("ss") and len(word) - len(ending) >= 3:
                word = word[:-len(ending)]
                break
        if word.endswith("e") and len(word) > 3:
            word = word[:-1]
        words.add(word[:-1] + "i" if word.endswith("y") else word)
    return words


def english_matches(query, names):
    # Share of the English words of the query found in each name (names: one word set per recipe), 0 to 1. Rare words
    # count more than common ones; words that are in no name at all do not count.
    words = english_words(query)
    weight = {word: np.log(len(names) / count) for word in words
              if 0 < (count := sum(word in name for name in names)) < len(names)}
    total = sum(weight.values())
    return np.array([sum(weight.get(word, 0.0) for word in words & name) / total if total else 0.0 for name in names],
                    dtype=np.float32)


def recipe_bonus(name_match, ingredients, terms, tags=0, traits=0):
    return (NAME_BONUS * name_match + INGREDIENT_BONUS * min(3, len(ingredients)) + TERM_BONUS * min(2, len(terms))
            + TAG_BONUS * tags + TRAIT_BONUS * traits)


ONE_WORD = re.compile("(?:我?想吃|想喝|有|加|含|用)?([一-鿿]{1,4}?)(?:的|料理|做的|做?的(?:料理|小吃|菜|食物|點心))?")


def one_word(query, found):
    # The food word when the query is nothing else (「芋頭」、「有花生的」), or "". Categories and tastes (「豬肉」、「辣的」)
    # have their own bonus.
    match = ONE_WORD.fullmatch(normalize_query(query))
    return match.group(1) if match and not found["prefer_tags"] and not found["prefer_traits"] else ""


def word_bonus(recipe, word):
    # Dishes named after the food or mainly made of it come before dishes that only have a little of it. A single
    # character (「粥」、「茶」) counts in the dish name only, because 「冰」 is also in 冰糖. Other foods with a similar name
    # do not count: 鹽酥雞 has 地瓜粉 but is no 地瓜 dish.
    if not word:
        return 0.0
    names = [name for item in recipe["ingredients"] for name in (item["name"], *item.get("aliases", []))]
    if len(word) == 1:
        return WORD_BONUS * (word in recipe["title"])
    share = float(text_names_food(recipe["title"], word))
    share += any(same_food(word, name) for name in recipe.get("main_ingredients", ())) + 0.5 * any(same_food(word, name) for name in names)
    return WORD_BONUS * share


def recipe_images(recipe):
    # Photo paths of a recipe as load_catalog lists them in "photos" (the main photo first).
    if "photos" in recipe:
        return [photo["image"] for photo in recipe["photos"]]
    return [recipe["image"]] if recipe.get("image") else []


def best_per_recipe(similarity, owner, count):
    # Highest similarity per recipe from per-photo similarities; recipes without photos get 0.
    best = np.full(count, -np.inf, dtype=np.float32)
    np.maximum.at(best, owner, similarity.astype(np.float32))
    return np.where(np.isfinite(best), best, 0).astype(np.float32)


def image_model(encoder):
    # Names the image model alone: encoders with the same image model (Chinese-CLIP with Simplified or Traditional
    # text) reuse each other's photo vectors instead of encoding every photo again.
    return json.dumps(getattr(encoder, "image_fingerprint", encoder.fingerprint), ensure_ascii=False)


def cached_photo_vectors(model, dimension):
    # {photo hash: vector} of every photo already computed with the same image model, in the saved vectors of the
    # repository or in any cache file.
    found = {}
    saved = catalog.DATA / SAVED_VECTORS
    for path in [*([saved] if saved.is_file() else []), *(CACHE_DIR.glob("*.npz") if CACHE_DIR.is_dir() else ())]:
        try:
            with np.load(path, allow_pickle=False) as stored:
                if "photo_keys" in stored.files and str(stored["image_model"]) == model:
                    vectors = stored["photos"]
                    if vectors.ndim == 2 and vectors.shape[1] == dimension:
                        found.update(zip(stored["photo_keys"].tolist(), vectors.astype(np.float32)))
        except (OSError, KeyError, ValueError, BadZipFile):
            continue
    return found


def encode_photos(encoder, paths, keys):
    # One vector per photo. Only photos without a cached vector are encoded, so switching photos on or off is quick.
    known = cached_photo_vectors(image_model(encoder), encoder.dimension)
    todo = [number for number, key in enumerate(keys) if key not in known]
    vectors = np.zeros((len(paths), encoder.dimension), dtype=np.float32)
    for number, key in enumerate(keys):
        if key in known:
            vectors[number] = known[key]
    # Limit decoded images in memory even when the photo collection grows.
    for start in range(0, len(todo), 12):
        batch = todo[start:start + 12]
        vectors[batch] = encoder.encode_images([read_photo(paths[number]) for number in batch])
    return vectors


def photo_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_cache(cache, **arrays):
    # Write a cache file in one step, so an interrupted run never leaves half a file.
    CACHE_DIR.mkdir(exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=CACHE_DIR, suffix=".npz", delete=False) as file:
            temporary = Path(file.name)
            np.savez_compressed(file, **arrays)
        temporary.replace(cache)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


# Food the database does not have (data/unknown_labels.json). Only used to reject photos: never a search result.
UNKNOWN_LABELS = "unknown_labels.json"
UNKNOWN_TEMPLATE = "一張{name}的照片"
# A photo is rejected when the listed foods together take more than this share of the softmax over all names (listed
# foods and dishes). The scale is the temperature CLIP models are trained with.
UNKNOWN_SHARE = 0.7
SHARE_SCALE = 100.0


def load_unknown_labels(path=None):
    # {"template", "min_share", "labels": [{"name", "class", "dataset", "prompts"}]}; no labels without the file.
    path = path or catalog.DATA / UNKNOWN_LABELS
    empty = {"template": UNKNOWN_TEMPLATE, "min_share": UNKNOWN_SHARE, "labels": []}
    if not path.is_file():
        return empty
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise ValueError(f"{path.name} 格式錯誤：{error}") from error
    template = str(data.get("template") or UNKNOWN_TEMPLATE)
    if "{name}" not in template:
        raise ValueError(f"{path.name} 的 template 必須包含 {{name}}。")
    labels = []
    for item in data.get("labels", []):
        name = str(item.get("name", "")).strip()
        if not name:
            continue
        prompts = [str(text).strip() for text in item.get("prompts") or [] if str(text).strip()]
        labels.append({"name": name, "class": str(item.get("class", "")), "dataset": str(item.get("dataset", "")),
                       "prompts": prompts or [template.format(name=name)]})
    return {"template": template, "min_share": float(data.get("min_share", UNKNOWN_SHARE)), "labels": labels}


# Dishes without photos take this quantile of the photo similarities of the other dishes, so they can still be found by
# their name instead of always coming last.
MISSING_PHOTO_QUANTILE = 0.9
# From this similarity on, two photos are the same picture (cropped or resized): the dish name does not matter then.
SAME_PHOTO = 0.97
# With at least this many photos in the index, a photo as close to one of them as index photos usually are to their
# nearest neighbour is answered with a dish, even when its name looks more like food the database does not have.
ENOUGH_PHOTOS = 50


def usual_similarity(vectors):
    # Median similarity of an index photo to its nearest other photo; copies of the same picture do not count.
    if len(vectors) < ENOUGH_PHOTOS:
        return SAME_PHOTO
    similarity = vectors @ vectors.T
    similarity[similarity >= SAME_PHOTO] = -1.0
    return min(SAME_PHOTO, float(np.median(similarity.max(axis=1))))


RRF_K = 10
# Text and photo search: photo score + HYBRID_TEXT times recipe score, like the search for photos with a text. On the test
# photos with three kinds of short texts this finds the dish more often than adding the ranks (py evaluate.py).
HYBRID_TEXT = 0.5
# Text and photo search: a dish without the meat (「有雞肉」) or kind of dish (「想喝湯」) in the text keeps this share of its score.
# The photo already stands for the look, so dishes that only look like it would otherwise fill the list.
MISSING_KIND = 0.4


def ranks(scores):
    # 1-based rank of every item, best score first.
    result = np.empty(len(scores), dtype=np.int64)
    result[np.argsort(-np.asarray(scores), kind="stable")] = np.arange(1, len(scores) + 1)
    return result


def named_kinds(recipes, found):
    # Factor per recipe for the meat (「有雞肉」) and the kind of dish (「想喝湯」) that the text asks for: 1 with all of
    # them, MISSING_KIND with none. Meat and kind count on their own, so 「雞肉湯」 needs both.
    factor = np.ones(len(recipes))
    for group in (MEAT_TAGS, KIND_TAGS):
        wanted = {tag for tag in found["prefer_tags"] if tag in group}
        if wanted:
            factor *= [MISSING_KIND + (1 - MISSING_KIND) * len(wanted & set(recipe.get("tags", []))) / len(wanted)
                       for recipe in recipes]
    return factor


# How well a dish fits the query, 0 to 1 (see fit_results). Every dish gets some similarity to every query, so the score
# of an ordinary dish (the median) counts as 0 and the best dish as 1.
# A dish below FIT_SHOWN is not listed, but there are always at least MIN_RESULTS. Set on the "dev" half of
# data/search_queries.json and on index photos compared with the other index photos, checked on the "test" half and on
# eval_photos (py evaluate.py).
FIT_SHOWN = {"text": 0.55, "photo": 0.55, "image": 0.65, "hybrid": 0.6}
MIN_RESULTS = 3
# With less than this between the best and an ordinary dish nothing really fits, so the best dish gets less than 100 %.
# Below NOTHING_FITS (「披薩」, which the database does not have) only MIN_RESULTS are listed, as a reference.
FIT_FULL = {"text": 0.25, "photo": 0.3, "image": 0.4, "hybrid": 0.4}
NOTHING_FITS = 0.6
# A dish keeps this share of its fit without any of the foods (「有蛋、有蚵仔」), the meat or kind of dish (「雞肉湯」) or the
# tastes (「辣的」) that the text names; with some of them it is in between.
MISSING_FOOD, MISSING_TRAIT = 0.4, 0.8


def share_factor(recipes, wanted, has, least):
    # least with none of the wanted things, 1 with all of them.
    if not wanted:
        return np.ones(len(recipes))
    return np.array([least + (1 - least) * sum(bool(has(recipe, item)) for item in wanted) / len(wanted) for recipe in recipes])


def fit_results(results, scores, foods, others, foods_only, least, full):
    # Returns (results sorted by how well they fit and with "fit", number of results that fit well enough).
    # results: the dishes that pass the conditions, best first. scores: {id: score} of every dish. foods and others:
    # {id: factor} for the named foods and for meat, kind and taste. least, full: FIT_SHOWN and FIT_FULL.
    # A sentence that describes a dish often names foods in other words than the recipe, so its best dish stays first;
    # only a plain list of foods (「有蛋 有蚵仔」) puts a dish that has them all before it. For such a list the dishes with none
    # of the foods come last and do not fit: 地瓜粥 is no answer to 「地瓜粉」, however similar the words are.
    base = float(np.median(list(scores.values())))
    raw = {result["id"]: max(0.0, scores[result["id"]] - base) for result in results}
    if max(raw.values(), default=0) <= 0:
        return [dict(result, fit=0.0) for result in results], 0
    first = max(raw, key=lambda key: ((foods[key] > MISSING_FOOD and raw[key] > 0, raw[key] * foods[key]) if foods_only else (True, raw[key])))
    top = raw[first] * (foods[first] if foods_only else 1)
    share = {key: min(1.0, value * foods[key] * others[key] / top) for key, value in raw.items()}
    share[first] = 1.0
    without = {key for key in share if foods_only and foods[key] <= MISSING_FOOD and foods[first] > MISSING_FOOD}
    lowest = min((value for key, value in share.items() if key not in without), default=1.0)
    share.update({key: min(share[key], lowest, MISSING_FOOD) for key in without})
    results = sorted(results, key=lambda result: (result["id"] != first, result["id"] in without, -share[result["id"]]))
    strength = min(1.0, top / full)
    return ([dict(result, fit=round(share[result["id"]] * strength, 4)) for result in results],
            sum(value >= least and key not in without for key, value in share.items()) if strength >= NOTHING_FITS else 0)


def score_fusion(text_scores, image_scores, text_weight=0.5):
    # Weighted sum of the two scores. The worst dish of each list starts at 0, so that named_kinds can scale the sum.
    text = np.asarray(text_scores) - np.min(text_scores)
    image = np.asarray(image_scores) - np.min(image_scores)
    return 2 * (text_weight * HYBRID_TEXT * text + (1 - text_weight) * image)


def rank_fusion(text_scores, image_scores, text_weight=0.5):
    # Weighted reciprocal rank fusion (RRF) of the two lists, kept to compare it with score_fusion.
    return text_weight / (RRF_K + ranks(text_scores)) + (1 - text_weight) / (RRF_K + ranks(image_scores))


def photo_views(image):
    # The whole photo and its middle half. On a phone photo with a lot of table around the plate, the middle shows the
    # dish much larger; averaging both scores finds it clearly more often (py evaluate.py --phone).
    width, height = image.size
    left, top = width // 4, height // 4
    return [image, image.crop((left, top, width - left, height - top))]


class ClipIndex:
    # model: "openai-clip" or "chinese-clip" (config.json when None). encoder: a ready encoder (tests, evaluate.py).
    # unknown_labels: as load_unknown_labels returns it (None reads data/unknown_labels.json).
    # name_weight: how much the dish name counts in photo search (config.json photo_name_weight when None).
    # center_weight: how much the middle of the query photo counts next to the whole photo (config.json
    # photo_center_weight when None).
    # text_encoder: the text-only model next to CLIP; None reads config.json (with a ready encoder: no text model),
    # False switches it off.
    def __init__(self, recipes, device=None, model=None, encoder=None, threshold=None, unknown_labels=None,
                 name_weight=None, text_encoder=None, center_weight=None):
        self.recipes = recipes
        self.ids = [recipe["id"] for recipe in recipes]
        self.food_words = food_words(recipes)
        self.english_names = [english_words(" ".join(name for name in (recipe["english"], *recipe["aliases"]) if name.isascii()))
                              for recipe in recipes]
        self.lock = threading.Lock()
        config = load_config()
        if text_encoder is None and encoder is None:
            text_encoder = make_text_encoder(config["text_model"], device)
        self.text_encoder = text_encoder or None
        if encoder is None:
            model = model or config["model"]
            print(f"正在載入 {model} 模型", flush=True)
            encoder = make_encoder(model, device)
        self.encoder = encoder
        self.model = encoder.name
        # Photo recognition is 「無法確定」 below this similarity (config.json uncertain_threshold, per model).
        self.threshold = config["uncertain_threshold"].get(encoder.name, 0.0) if threshold is None else threshold
        self.name_weight = float(config["photo_name_weight"].get(encoder.name, 0.0) if name_weight is None else name_weight)
        self.center_weight = float(config["photo_center_weight"].get(encoder.name, 0.0) if center_weight is None else center_weight)
        # Zero-shot prompts: 「一張<dish>的照片」 for every recipe (also used to rank dishes, see photo_ranking) and the
        # prompts of every food the database does not have. A photo that fits such a food better than every dish is
        # not matched to a Taiwanese dish.
        unknown = load_unknown_labels() if unknown_labels is None else unknown_labels
        self.unknown_labels = unknown["labels"]
        self.unknown_share = float(unknown.get("min_share", UNKNOWN_SHARE))
        prompts = []
        if self.unknown_labels or self.name_weight:
            template = unknown.get("template", UNKNOWN_TEMPLATE)
            prompts = [template.format(name=recipe.get("photo_prompt") or recipe["title"]) for recipe in recipes]
            prompts += [text for label in self.unknown_labels for text in label["prompts"]]
        self.unknown_owner = np.array([number for number, label in enumerate(self.unknown_labels)
                                       for _ in label["prompts"]], dtype=np.int64)
        self.text_vectors, self.photo_vectors, self.photo_owner, prompt_vectors = self._recipe_vectors(recipes, prompts)
        self.dish_prompt_vectors = prompt_vectors[:len(recipes) if prompts else 0]
        self.unknown_prompt_vectors = prompt_vectors[len(recipes) if prompts else 0:]
        # Some recipe texts and photos are close to every query. How close one is to the names of all dishes, compared
        # with the average, is subtracted from its similarity to a text query.
        names = (self.dish_prompt_vectors if len(self.dish_prompt_vectors) else self.text_vectors).mean(axis=0)
        self.text_offset, self.photo_offset = [
            (vectors @ names - (vectors @ names).mean() if len(vectors) else np.zeros(0)).astype(np.float32)
            for vectors in (self.text_vectors, self.photo_vectors)]
        self.sentence_vectors = (self.text_encoder.encode_texts([recipe_sentence(recipe) for recipe in recipes])
                                 if self.text_encoder else None)
        self.has_photo = np.bincount(self.photo_owner, minlength=len(recipes)) > 0
        self.usual_similarity = usual_similarity(self.photo_vectors)
        # One vector per recipe for 「外觀相似」: the normalised mean of its photo vectors (zero without photos).
        self.image_vectors = np.zeros_like(self.text_vectors)
        np.add.at(self.image_vectors, self.photo_owner, self.photo_vectors)
        norms = np.linalg.norm(self.image_vectors, axis=1, keepdims=True)
        self.image_vectors = np.divide(self.image_vectors, norms, out=np.zeros_like(self.image_vectors), where=norms > 0)

    def _recipe_vectors(self, recipes, prompts=()):
        # Text vector of every recipe, one vector per photo and the recipe each photo belongs to, and the vectors of
        # the zero-shot prompts.
        texts = [recipe_text(recipe) for recipe in recipes]
        prompts = list(prompts)
        images = [(index, image) for index, recipe in enumerate(recipes) for image in recipe_images(recipe)]
        photos = [(index, photo_file(image)) for index, image in images]
        self.photo_images = [image for _, image in images]
        owner = np.array([index for index, _ in photos], dtype=np.int64)
        photo_keys = [photo_hash(path) for _, path in photos]
        images_used = [image_model(self.encoder), owner.tolist(), photo_keys]
        config = json.dumps([self.encoder.fingerprint, self.ids, texts, images_used, prompts], ensure_ascii=False)
        fingerprint = hashlib.sha256(config.encode("utf-8"))
        cache = CACHE_DIR / f"{self.encoder.cache_name}-{fingerprint.hexdigest()[:24]}.npz"
        dimension = self.encoder.dimension
        if cache.is_file():
            try:
                with np.load(cache, allow_pickle=False) as stored:
                    text_vectors = stored["text"]
                    photo_vectors = stored["photos"]
                    stored_owner = stored["owner"]
                    prompt_vectors = stored["prompts"]
                if (text_vectors.shape == (len(recipes), dimension) and photo_vectors.shape == (len(photos), dimension)
                        and prompt_vectors.shape == (len(prompts), dimension) and np.array_equal(stored_owner, owner)):
                    return text_vectors, photo_vectors, owner, prompt_vectors
            except (OSError, KeyError, ValueError, BadZipFile):
                pass

        print(f"正在用 {self.encoder.name} 建立 {len(recipes)} 道食譜的文字索引與 {len(photos)} 張照片的圖片索引",
              flush=True)
        text_vectors = self.encoder.encode_texts(texts)
        prompt_vectors = (self.encoder.encode_texts(prompts) if prompts
                          else np.zeros((0, dimension), dtype=np.float32))
        photo_vectors = encode_photos(self.encoder, [path for _, path in photos], photo_keys)
        if text_vectors.shape[1] != dimension:
            raise RuntimeError("文字模型與圖片模型的向量維度不一致。")
        save_cache(cache, text=text_vectors, photos=photo_vectors, owner=owner, prompts=prompt_vectors,
                   photo_keys=np.array(photo_keys, dtype="U64"), image_model=np.array(image_model(self.encoder)))
        # Older caches of the same model are outdated now.
        pattern = re.compile(re.escape(self.encoder.cache_name) + r"-[0-9a-f]{24}\.npz")
        for old in CACHE_DIR.glob("*.npz"):
            if old != cache and pattern.fullmatch(old.name):
                old.unlink(missing_ok=True)
        return text_vectors, photo_vectors, owner, prompt_vectors

    def photo_ranking(self, vector):
        # (score, photo similarity) of every dish for a photo vector.
        # score = similarity of the closest photo of the dish + name_weight x (similarity to 「一張<dish>的照片」 - the
        # best name similarity of all dishes). The dish whose name fits best keeps its photo similarity; a dish that
        # only has a similar-looking photo loses points. With name_weight 0 only the photos count. A recipe can set
        # "photo_prompt" in catalog.json when its name alone is misleading (獅子頭 is a meatball, not a lion's head).
        similarity = self.photo_scores(vector)
        if not self.name_weight or not len(self.dish_prompt_vectors):
            return similarity, similarity
        base = similarity.copy()
        missing = float(np.quantile(similarity[self.has_photo], MISSING_PHOTO_QUANTILE)) if self.has_photo.any() else 0.0
        base[~self.has_photo] = missing
        names = self.dish_prompt_vectors @ vector
        best_name = float(names.max())
        scores = base + self.name_weight * (names - best_name)
        scores = np.where(similarity >= SAME_PHOTO, similarity, scores)
        return scores, similarity

    def encode_query(self, image):
        # Vectors of a query photo, one row per view.
        return self.encoder.encode_images(photo_views(image) if self.center_weight else [image])

    def rank_views(self, vectors):
        # photo_ranking for the vectors of encode_query: (weighted average score, best photo similarity of any view,
        # the vector of the view with the best score, which decides whether the photo shows some other food).
        vectors = np.atleast_2d(vectors)
        ranked = [self.photo_ranking(vector) for vector in vectors]
        if len(ranked) == 1 or ranked[0][1].max(initial=0.0) >= SAME_PHOTO:
            return (*ranked[0], vectors[0])
        scores = (1 - self.center_weight) * ranked[0][0] + self.center_weight * ranked[1][0]
        best = max(range(len(ranked)), key=lambda number: ranked[number][0].max())
        return scores, np.maximum(ranked[0][1], ranked[1][1]), vectors[best]

    def unknown_match(self, vector):
        # The food the database does not have that a photo vector looks like, or None. The similarities to every name are
        # turned into shares (softmax), so many foreign foods that each fit a little also count: a food that is not
        # listed itself is still rejected when it looks like foreign food in general. A photo that is really close to a
        # photo in the index is never rejected (see usual_similarity).
        if not self.unknown_labels or self.photo_scores(vector).max(initial=0.0) >= self.usual_similarity:
            return None
        dish_scores = self.dish_prompt_vectors @ vector
        label_scores = best_per_recipe(self.unknown_prompt_vectors @ vector, self.unknown_owner, len(self.unknown_labels))
        best, dish = int(np.argmax(label_scores)), int(np.argmax(dish_scores))
        if label_scores[best] <= dish_scores[dish]:
            return None
        weights = np.exp(SHARE_SCALE * (np.concatenate([label_scores, dish_scores]) - label_scores[best]))
        if weights[:len(label_scores)].sum() <= self.unknown_share * weights.sum():
            return None
        label = self.unknown_labels[best]
        return {"name": label["name"], "class": label["class"], "dataset": label["dataset"],
                "score": float(label_scores[best]), "dish": self.ids[dish], "dish_score": float(dish_scores[dish]),
                "candidates": len(self.recipes) + len(self.unknown_labels)}

    def photo_scores(self, vector):
        # Similarity of every recipe to a query vector: the best of its photos (0 for recipes without photos).
        return best_per_recipe(self.photo_vectors @ vector, self.photo_owner, len(self.recipes))

    def named_factors(self, query, embedded_query, found):
        # ({id: factor of the named foods}, {id: factor of meat, kind of dish and taste}, the text is only a list of foods).
        # A dish that is named in the text keeps its full fit.
        normalized = normalize_query(query)
        named = name_matches(normalized, self.recipes)
        names = [name for recipe in self.recipes if (name := longest_name_match(normalized, recipe)) and not name.isascii()]
        foods = named_foods(embedded_query, self.food_words, names)
        food = share_factor(self.recipes, foods, has_named_food, MISSING_FOOD)
        other = named_kinds(self.recipes, found) * share_factor(
            self.recipes, found["prefer_traits"], lambda recipe, trait: trait in recipe.get("traits", ()), MISSING_TRAIT)
        return (dict(zip(self.ids, np.where(named, 1.0, food).tolist())),
                dict(zip(self.ids, np.where(named, 1.0, other).tolist())), only_foods(embedded_query, foods))

    def search(self, mode, target, query, photo, *, use_bonus=True, use_conditions=True, text_weight=0.5,
               conditions=None, fusion=score_fusion, everything=False):
        # Rank recipes and explain each result.
        # Returns {"results": [...], "conditions": [...], "people": int | None, "query": str}.
        # Every result holds the final score, how well it fits ("fit", 0 to 1, shown in percent) and the signals that
        # produced the score. Dishes that do not fit are left out (see FIT_SHOWN); everything=True keeps SEARCH_LIMIT
        # dishes to compare rankings (evaluate.py).
        # conditions: already parsed (and possibly changed) conditions of the query, used by the chat follow-ups.
        # photo: a data URL, a file, a picture or the vectors of encode_query (evaluate.py).
        image_vector = photo if isinstance(photo, np.ndarray) and mode != "text" else None
        image = read_photo(photo) if mode != "text" and image_vector is None else None
        if conditions is not None:
            found = conditions
        else:
            found = parse_conditions(query) if mode != "image" and use_conditions else parse_conditions("")
        embedded_query = embedded_text(query, found) if mode != "image" else ""
        # Nothing but conditions (「素食」, 「30 分鐘內」): no text to compare with a dish.
        no_dish = mode != "image" and only_conditions(query, found)
        with self.lock:
            if mode != "image":
                text_vector = self.encoder.encode_texts([embedded_query])[0]
                if self.text_encoder:
                    sentence_vector = self.text_encoder.encode_texts([embedded_query])[0]
            if image is not None:
                image_vector = self.encode_query(image)

        signals = [{} for _ in self.recipes]
        if mode != "image":
            normalized = normalize_query(query)
            text_similarity = self.text_vectors @ text_vector
            meaning = self.sentence_vectors @ sentence_vector if self.text_encoder else np.zeros(len(self.recipes))
            photo_similarity = self.photo_scores(text_vector)
            names = name_matches(normalized, self.recipes)
            english = english_matches(query, self.english_names)
            bonus = ENGLISH_BONUS * english
            word = one_word(query, found)
            for index, recipe in enumerate(self.recipes):
                exact_name, ingredients = recipe_matches(normalized, recipe, names[index])
                terms = matched_terms(normalized, recipe)
                bonus[index] += recipe_bonus(exact_name, ingredients, terms, *preferences(recipe, found))
                bonus[index] += word_bonus(recipe, word)
                signals[index].update(
                    text_similarity=float(text_similarity[index]),
                    photo_similarity=float(photo_similarity[index]),
                    name_match=bool(exact_name),
                    matched_ingredients=ingredients,
                    matched_terms=terms[:2],
                )
                if self.text_encoder:
                    signals[index]["meaning_similarity"] = float(meaning[index])
                if english[index]:
                    signals[index]["english_match"] = float(english[index])
            recipe_scores = text_similarity - self.text_offset + SENTENCE_WEIGHT * meaning + (bonus if use_bonus else 0)
        if image_vector is not None:
            image_scores, image_similarity, best_view = self.rank_views(image_vector)
            for index in range(len(self.recipes)):
                signals[index]["image_similarity"] = float(image_similarity[index])

        if mode == "text":
            scores = recipe_scores
            if target == "photo":
                photo_scores = best_per_recipe(self.photo_vectors @ text_vector - self.photo_offset, self.photo_owner,
                                               len(self.recipes))
                scores = photo_scores + RECIPE_WEIGHT * recipe_scores if use_bonus else photo_similarity
        elif mode == "image":
            scores = image_scores
        else:
            scores = image_scores if no_dish else fusion(recipe_scores, image_scores, text_weight)
            for index, (text_rank, image_rank) in enumerate(zip(ranks(recipe_scores), ranks(image_scores))):
                signals[index].update(text_rank=int(text_rank), image_rank=int(image_rank))

        order = np.argsort(-scores, kind="stable")
        results = [
            {"id": self.ids[index], "score": float(scores[index]), "signals": signals[index]}
            for index in order
        ]
        results = apply_conditions(results, self.recipes, found)
        kind = "photo" if mode == "text" and target == "photo" else "image" if no_dish and mode == "hybrid" else mode
        fitting = SEARCH_LIMIT
        if found["pantry"]:
            # The share of the ingredients on hand decides (see apply_conditions).
            top = max((result["score"] for result in results), default=0) or 1
            results = [dict(result, fit=round(result["score"] / top, 4)) for result in results]
            fitting = sum(result["fit"] >= FIT_SHOWN[kind] for result in results)
        elif use_bonus:
            all_same = dict.fromkeys(self.ids, 1.0)
            factors = (all_same, all_same, False) if mode == "image" else self.named_factors(query, embedded_query, found)
            results, fitting = fit_results(results, dict(zip(self.ids, scores.tolist())), *factors, FIT_SHOWN[kind], FIT_FULL[kind])
            if no_dish and mode == "text":
                # Every dish that meets the conditions fits, and all of them are listed (「列出 500 kcal 以下沒有海鮮」).
                results, fitting = [dict(result, fit=1.0) for result in results], len(results)
        limit = len(results) if no_dish and mode == "text" and not everything else SEARCH_LIMIT
        shown = min(len(results), limit, max(MIN_RESULTS, fitting))
        return {
            "results": results[:SEARCH_LIMIT if everything else shown],
            "shown": shown,
            "conditions": condition_labels(found),
            "people": found["people"],
            "query": embedded_query,
            # Photo search: the food the database does not have that the photo looks like (the page then shows
            # 「這看起來像…」 and the closest dishes only as a reference).
            "unknown": self.unknown_match(best_view) if mode == "image" else None,
            # Similarity of the closest photo of any dish, compared with the 「無法確定」 threshold.
            "best_photo": float(image_similarity.max()) if mode == "image" else None,
        }

    def recognize(self, photo, top=5, threshold=None):
        # Photo recognition: the `top` best dishes (see photo_ranking), whether the answer is 「無法確定」 (no photo in
        # the index is similar enough) and the food the database does not have that the photo looks like ("unknown",
        # see unknown_match). Each result names the closest photo, or None for a dish without photos. "vectors": the photo
        # and its centre view, for plates.PlateReader.several.
        image = read_photo(photo)
        with self.lock:
            vectors = self.encode_query(image)
        similarity = (self.photo_vectors @ vectors.T).max(axis=1)
        scores, photo_similarity, vector = self.rank_views(vectors)
        order = [index for index in np.argsort(-scores, kind="stable") if self.has_photo[index] or self.name_weight][:top]
        results = []
        for index in order:
            members = np.nonzero(self.photo_owner == index)[0]
            closest = self.photo_images[int(members[np.argmax(similarity[members])])] if len(members) else None
            results.append({"id": self.ids[index], "score": float(scores[index]),
                            "photo_similarity": float(photo_similarity[index]) if len(members) else None,
                            "photo": closest})
        threshold = self.threshold if threshold is None else threshold
        best = results[0]["score"] if results else 0.0
        second = results[1]["score"] if len(results) > 1 else 0.0
        best_photo = float(photo_similarity.max()) if results else 0.0
        return {"results": results, "uncertain": best_photo < threshold, "threshold": threshold,
                "margin": best - second, "best_photo": best_photo,
                "model": self.model, "unknown": self.unknown_match(vector), "vectors": vectors}

    def typical_photos(self):
        # {recipe id: position in its photo list of the photo closest to the mean of its photos}, for recipes
        # with more than one photo. Used to pick a representative main photo among dataset photos.
        result = {}
        for index, recipe_id in enumerate(self.ids):
            members = np.nonzero(self.photo_owner == index)[0]
            if len(members) > 1:
                result[recipe_id] = int(np.argmax(self.photo_vectors[members] @ self.image_vectors[index]))
        return result

    def similar_dishes(self, limit=3):
        # Visually similar dishes for every recipe: cosine similarity of the mean photo vectors of two dishes.
        similarity = self.image_vectors @ self.image_vectors.T
        result = {}
        for index, recipe_id in enumerate(self.ids):
            if not self.has_photo[index]:
                result[recipe_id] = []
                continue
            order = [other for other in np.argsort(-similarity[index], kind="stable")
                     if other != index and self.has_photo[other]]
            result[recipe_id] = [
                {"id": self.ids[other], "score": round(float(similarity[index, other]), 3)}
                for other in order[:limit]
            ]
        return result
