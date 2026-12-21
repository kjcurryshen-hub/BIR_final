"""Multilingual CLIP embedding, cosine similarity, hybrid rank fusion and explanations."""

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
import torch
from PIL import Image, ImageOps, UnidentifiedImageError
from sentence_transformers import SentenceTransformer

from catalog import ROOT, WEB
from conditions import apply_conditions, clean_query, condition_labels, parse_conditions

IMAGE_MODEL = "sentence-transformers/clip-ViT-B-32"
TEXT_MODEL = "sentence-transformers/clip-ViT-B-32-multilingual-v1"
IMAGE_REVISION = "327ab6726d33c0e22f920c83f2ff9e4bd38ca37f"
TEXT_REVISION = "58edf8cada9e398793dca955574a48cbb7f18be2"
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
    """Longest dish name or alias of the recipe found in the normalized query ("" if none)."""
    found = ""
    for text in [recipe["title"], recipe["english"], *recipe["aliases"]]:
        term = normalize_query(text)
        if term and len(term) > len(found) and has_term(query, [text]):
            found = term
    return found


def name_matches(query, recipes):
    """Which recipes name-match the query, keeping only the most specific names.

    A recipe whose matched name sits inside a longer name matched by another recipe
    loses its name match: for 「滷肉飯」, 滷肉飯 wins over 滷五花肉 (alias 滷肉).
    """
    found = [longest_name_match(query, recipe) for recipe in recipes]
    matched = {term for term in found if term}
    return [bool(term) and not any(term != other and term in other for other in matched) for term in found]


def recipe_matches(query, recipe, exact_name=None):
    """Return (dish name matched, matched ingredient names) for a normalized query."""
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


RRF_K = 10


def ranks(scores):
    """1-based rank of every item, best score first."""
    result = np.empty(len(scores), dtype=np.int64)
    result[np.argsort(-np.asarray(scores), kind="stable")] = np.arange(1, len(scores) + 1)
    return result


def rank_fusion(text_scores, image_scores, text_weight=0.5):
    """Weighted reciprocal rank fusion across the two retrieval lists (equal weight by default)."""
    return text_weight / (RRF_K + ranks(text_scores)) + (1 - text_weight) / (RRF_K + ranks(image_scores))


class ClipIndex:
    def __init__(self, recipes, device=None):
        self.recipes = recipes
        self.ids = [recipe["id"] for recipe in recipes]
        self.lock = threading.Lock()
        device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        if device == "cpu":
            torch.set_num_threads(min(torch.get_num_threads(), 4))
        print(f"正在載入 CLIP 模型（{device}）", flush=True)
        self.text_model = SentenceTransformer(TEXT_MODEL, revision=TEXT_REVISION, device=device)
        self.image_model = SentenceTransformer(IMAGE_MODEL, revision=IMAGE_REVISION, device=device)
        self.text_vectors, self.image_vectors = self._recipe_vectors(recipes)

    def _recipe_vectors(self, recipes):
        texts = [recipe_text(recipe) for recipe in recipes]
        photos = [WEB / recipe["image"] if recipe.get("image") else None for recipe in recipes]
        self.has_photo = np.array([path is not None for path in photos])
        config = json.dumps([IMAGE_MODEL, IMAGE_REVISION, TEXT_MODEL, TEXT_REVISION, self.ids, texts], ensure_ascii=False)
        fingerprint = hashlib.sha256(config.encode("utf-8"))
        for path in photos:
            fingerprint.update(hashlib.sha256(path.read_bytes()).digest() if path else b"no-photo")
        cache = CACHE_DIR / f"{fingerprint.hexdigest()}.npz"
        if cache.is_file():
            try:
                with np.load(cache, allow_pickle=False) as stored:
                    text_vectors = stored["text"]
                    image_vectors = stored["image"]
                shape = (len(recipes), self.text_model.get_sentence_embedding_dimension())
                if text_vectors.shape == image_vectors.shape == shape:
                    return text_vectors, image_vectors
            except (OSError, KeyError, ValueError, BadZipFile):
                pass

        print(f"正在建立 {len(recipes)} 道食譜的文字與圖片索引", flush=True)
        text_vectors = self.text_model.encode(texts, batch_size=12, normalize_embeddings=True)
        # Limit decoded images in memory even when the recipe collection grows.
        # Recipes without a photo keep a zero vector: every photo similarity with them is 0.
        image_vectors = np.zeros_like(text_vectors)
        with_photo = [i for i, path in enumerate(photos) if path is not None]
        for start in range(0, len(with_photo), 12):
            chunk = with_photo[start:start + 12]
            images = [read_photo(photos[i]) for i in chunk]
            image_vectors[chunk] = self.image_model.encode(images, batch_size=12, normalize_embeddings=True)
        if text_vectors.shape != image_vectors.shape:
            raise RuntimeError("文字模型與圖片模型的向量維度不一致。")
        CACHE_DIR.mkdir(exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=CACHE_DIR, suffix=".npz", delete=False) as file:
                temporary = Path(file.name)
                np.savez_compressed(file, text=text_vectors, image=image_vectors)
            temporary.replace(cache)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        return text_vectors, image_vectors

    def search(self, mode, target, query, photo, *, use_bonus=True, use_conditions=True, text_weight=0.5):
        """Rank recipes and explain each result.

        Returns {"results": [...], "conditions": [...], "people": int | None, "query": str}.
        Every result holds the final score and the signals that produced it.
        """
        image = read_photo(photo) if mode in ("image", "hybrid") else None
        found = parse_conditions(query) if mode != "image" and use_conditions else parse_conditions("")
        embedded_query = clean_query(query, found) if mode != "image" else ""
        with self.lock, torch.inference_mode():
            if mode != "image":
                text_vector = self.text_model.encode([embedded_query], normalize_embeddings=True)[0]
            if image is not None:
                image_vector = self.image_model.encode([image], normalize_embeddings=True)[0]

        signals = [{} for _ in self.recipes]
        if mode != "image":
            normalized = normalize_query(query)
            text_similarity = self.text_vectors @ text_vector
            photo_similarity = self.image_vectors @ text_vector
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
            image_similarity = self.image_vectors @ image_vector
            for index in range(len(self.recipes)):
                signals[index]["image_similarity"] = float(image_similarity[index])

        if mode == "text":
            scores = photo_similarity if target == "photo" else recipe_scores
        elif mode == "image":
            scores = image_similarity
        else:
            scores = rank_fusion(recipe_scores, image_similarity, text_weight)
            for index, (text_rank, image_rank) in enumerate(zip(ranks(recipe_scores), ranks(image_similarity))):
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
        }

    def similar_dishes(self, limit=3):
        """Visually similar dishes for every recipe, from photo-to-photo cosine similarity."""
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
