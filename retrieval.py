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
from conditions import apply_conditions, clean_query, condition_labels, parse_conditions
from encoders import load_config, make_encoder

# Vector caches: <model>-<fingerprint>.npz, so another model or other recipes and photos build a new index.
CACHE_DIR = ROOT / ".clip-index"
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


NAME_BONUS = 0.22
INGREDIENT_BONUS = 0.09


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
        if item["nutrient_id"] != "water" and has_term(query, [item["name"], *item.get("aliases", [])])
    ]
    return exact_name, ingredients


def recipe_bonus(query, recipe, exact_name=None):
    exact_name, ingredients = recipe_matches(query, recipe, exact_name)
    return NAME_BONUS * exact_name + INGREDIENT_BONUS * min(3, len(ingredients))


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
    # {photo hash: vector} of every photo already computed with the same image model, in any cache file.
    found = {}
    for path in CACHE_DIR.glob("*.npz") if CACHE_DIR.is_dir() else ():
        try:
            with np.load(path, allow_pickle=False) as stored:
                if "photo_keys" in stored.files and str(stored["image_model"]) == model:
                    vectors = stored["photos"]
                    if vectors.ndim == 2 and vectors.shape[1] == dimension:
                        found.update(zip(stored["photo_keys"].tolist(), vectors))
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


RRF_K = 10


def ranks(scores):
    # 1-based rank of every item, best score first.
    result = np.empty(len(scores), dtype=np.int64)
    result[np.argsort(-np.asarray(scores), kind="stable")] = np.arange(1, len(scores) + 1)
    return result


def rank_fusion(text_scores, image_scores, text_weight=0.5):
    # Weighted reciprocal rank fusion across the two retrieval lists (equal weight by default).
    return text_weight / (RRF_K + ranks(text_scores)) + (1 - text_weight) / (RRF_K + ranks(image_scores))


class ClipIndex:
    # model: "openai-clip" or "chinese-clip" (config.json when None). encoder: a ready encoder (tests, evaluate.py).
    # unknown_labels: as load_unknown_labels returns it (None reads data/unknown_labels.json).
    # name_weight: how much the dish name counts in photo search (config.json photo_name_weight when None).
    def __init__(self, recipes, device=None, model=None, encoder=None, threshold=None, unknown_labels=None,
                 name_weight=None):
        self.recipes = recipes
        self.ids = [recipe["id"] for recipe in recipes]
        self.lock = threading.Lock()
        config = load_config()
        if encoder is None:
            model = model or config["model"]
            print(f"正在載入 {model} 模型", flush=True)
            encoder = make_encoder(model, device)
        self.encoder = encoder
        self.model = encoder.name
        # Photo recognition is 「無法確定」 below this similarity (config.json uncertain_threshold, per model).
        self.threshold = config["uncertain_threshold"].get(encoder.name, 0.0) if threshold is None else threshold
        self.name_weight = float(config["photo_name_weight"].get(encoder.name, 0.0) if name_weight is None else name_weight)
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
        self.has_photo = np.bincount(self.photo_owner, minlength=len(recipes)) > 0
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

    def unknown_match(self, vector):
        # The food the database does not have that a photo vector looks like, or None. The similarities to every name are
        # turned into shares (softmax), so many foreign foods that each fit a little also count: a food that is not
        # listed itself is still rejected when it looks like foreign food in general. The same picture as a photo in the
        # index is never rejected.
        if not self.unknown_labels or self.photo_scores(vector).max(initial=0.0) >= SAME_PHOTO:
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

    def search(self, mode, target, query, photo, *, use_bonus=True, use_conditions=True, text_weight=0.5,
               conditions=None):
        # Rank recipes and explain each result.
        # Returns {"results": [...], "conditions": [...], "people": int | None, "query": str}.
        # Every result holds the final score and the signals that produced it.
        # conditions: already parsed (and possibly changed) conditions of the query, used by the chat follow-ups.
        image = read_photo(photo) if mode in ("image", "hybrid") else None
        if conditions is not None:
            found = conditions
        else:
            found = parse_conditions(query) if mode != "image" and use_conditions else parse_conditions("")
        embedded_query = clean_query(query, found) if mode != "image" else ""
        with self.lock:
            if mode != "image":
                text_vector = self.encoder.encode_texts([embedded_query])[0]
            if image is not None:
                image_vector = self.encoder.encode_images([image])[0]

        signals = [{} for _ in self.recipes]
        if mode != "image":
            normalized = normalize_query(query)
            text_similarity = self.text_vectors @ text_vector
            photo_similarity = self.photo_scores(text_vector)
            names = name_matches(normalized, self.recipes)
            for index, recipe in enumerate(self.recipes):
                exact_name, ingredients = recipe_matches(normalized, recipe, names[index])
                signals[index].update(
                    text_similarity=float(text_similarity[index]),
                    photo_similarity=float(photo_similarity[index]),
                    name_match=bool(exact_name),
                    matched_ingredients=ingredients,
                )
            bonus = np.array([recipe_bonus(normalized, recipe, names[index])
                              for index, recipe in enumerate(self.recipes)], dtype=np.float32)
            recipe_scores = text_similarity + (bonus if use_bonus else 0)
        if image is not None:
            image_scores, image_similarity = self.photo_ranking(image_vector)
            for index in range(len(self.recipes)):
                signals[index]["image_similarity"] = float(image_similarity[index])

        if mode == "text":
            scores = photo_similarity if target == "photo" else recipe_scores
        elif mode == "image":
            scores = image_scores
        else:
            scores = rank_fusion(recipe_scores, image_scores, text_weight)
            for index, (text_rank, image_rank) in enumerate(zip(ranks(recipe_scores), ranks(image_scores))):
                signals[index].update(text_rank=int(text_rank), image_rank=int(image_rank))

        order = np.argsort(-scores, kind="stable")
        results = [
            {"id": self.ids[index], "score": float(scores[index]), "signals": signals[index]}
            for index in order
        ]
        results = apply_conditions(results, self.recipes, found)[:SEARCH_LIMIT]
        return {
            "results": results,
            "conditions": condition_labels(found),
            "people": found["people"],
            "query": embedded_query,
            # Photo search: the food the database does not have that the photo looks like (the page then shows
            # 「這看起來像…」 and the closest dishes only as a reference).
            "unknown": self.unknown_match(image_vector) if mode == "image" else None,
            # Similarity of the closest photo of any dish, compared with the 「無法確定」 threshold.
            "best_photo": float(image_similarity.max()) if mode == "image" else None,
        }

    def recognize(self, photo, top=5, threshold=None):
        # Photo recognition: the `top` best dishes (see photo_ranking), whether the answer is 「無法確定」 (no photo in
        # the index is similar enough) and the food the database does not have that the photo looks like ("unknown",
        # see unknown_match). Each result names the closest photo, or None for a dish without photos.
        image = read_photo(photo)
        with self.lock:
            vector = self.encoder.encode_images([image])[0]
        similarity = self.photo_vectors @ vector
        scores, photo_similarity = self.photo_ranking(vector)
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
                "model": self.model, "unknown": self.unknown_match(vector)}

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
