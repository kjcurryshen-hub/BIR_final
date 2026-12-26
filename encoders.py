# Image and text encoders behind retrieval.ClipIndex. Every encoder returns L2-normalised float32 vectors:
#   encode_images(list of PIL images) -> array (n, dimension)
#   encode_texts(list of str)         -> array (n, dimension)
#
# Models (config.json "model"; py app.py --model and py evaluate.py --model override it):
#   openai-clip   the project's original pair: OpenAI CLIP ViT-B/32 for photos and its multilingual distilled text
#                 encoder (sentence-transformers).
#   chinese-clip  OFA-Sys/chinese-clip-vit-base-patch16 (transformers ChineseCLIPModel): photos and text in one
#                 model. config.json "chinese_clip_simplified": false keeps the text in Traditional Chinese (the
#                 default, it scored higher in eval_report.md); true converts it to Simplified Chinese with OpenCC
#                 (t2s) before encoding, as the model was trained on Simplified captions.
#   chinese-clip-large  the larger OFA-Sys/chinese-clip-vit-large-patch14, used the same way.
#   chinese-clip-mix    both Chinese-CLIP models together, the default: similarity = 0.3 x base + 0.7 x large.
#
# SentenceEncoder is a text-only model (config.json "text_model"): BAAI/bge-small-zh-v1.5 compares the meaning of the
# query with the recipe descriptions, next to CLIP. It never sees a photo.
# Only the pretrained weights are used, for inference; nothing is fine-tuned.

import json
import os
from pathlib import Path

import numpy as np

# transformers would download a second copy of the Chinese-CLIP weights (another 2.4 GB) in the background.
os.environ.setdefault("DISABLE_SAFETENSORS_CONVERSION", "true")

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "config.json"
MODELS = ("openai-clip", "chinese-clip", "chinese-clip-large", "chinese-clip-mix")
TEXT_MODELS = ("bge-small-zh", "")
# Values used when config.json does not set them (the same as the project's config.json).
#   uncertain_threshold      a photo is 「無法確定」 when its most similar dish scores below this (cosine similarity,
#                            per model; see py evaluate.py --sweep)
#   chinese_clip_simplified  false: Chinese-CLIP reads the text as it is (Traditional); true: converted to Simplified
#   photo_center_weight      photo search: how much the middle half of the photo counts next to the whole photo (0: whole
#                            photo only; per model, see retrieval.photo_views)
#   photo_name_weight        photo search: how much 「一張<dish>的照片」 counts next to the most similar photo of the
#                            dish (0: photos only; per model, see retrieval.ClipIndex.photo_ranking)
#   text_model               the text-only model that helps the text search ("" switches it off)
DEFAULT_CONFIG = {"model": "chinese-clip-mix", "text_model": "bge-small-zh", "chinese_clip_simplified": False,
                  "photo_center_weight": {"openai-clip": 0.0, "chinese-clip": 0.5, "chinese-clip-large": 0.5,
                                          "chinese-clip-mix": 0.5},
                  "photo_name_weight": {"openai-clip": 0.0, "chinese-clip": 3.0, "chinese-clip-large": 3.0,
                                        "chinese-clip-mix": 3.0},
                  "uncertain_threshold": {"openai-clip": 0.8, "chinese-clip": 0.72, "chinese-clip-large": 0.72,
                                          "chinese-clip-mix": 0.7}}


def load_config(path=CONFIG):
    config = json.loads(json.dumps(DEFAULT_CONFIG))
    if path.is_file():
        try:
            stored = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            raise ValueError(f"config.json 格式錯誤：{error}") from error
        for key, value in stored.items():
            if isinstance(value, dict) and isinstance(config.get(key), dict):
                config[key].update(value)
            else:
                config[key] = value
    if config["model"] not in MODELS:
        raise ValueError(f"config.json 的 model 必須是 {'、'.join(MODELS)}，目前是「{config['model']}」。")
    if config["text_model"] not in TEXT_MODELS:
        raise ValueError(f"config.json 的 text_model 必須是 {TEXT_MODELS[0]} 或空字串，目前是「{config['text_model']}」。")
    if not isinstance(config["chinese_clip_simplified"], bool):
        raise ValueError("config.json 的 chinese_clip_simplified 必須是 true 或 false。")
    return config


def normalize(vectors):
    vectors = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return np.divide(vectors, norms, out=np.zeros_like(vectors), where=norms > 0)


def pick_device(device=None):
    import torch
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    if device == "cpu":
        torch.set_num_threads(min(torch.get_num_threads(), 4))
    return device


def as_numpy(value):
    return value.detach().float().cpu().numpy() if hasattr(value, "detach") else np.asarray(value)


def to_device(inputs, device):
    return {key: value.to(device) if hasattr(value, "to") else value for key, value in dict(inputs).items()}


def inference():
    import torch
    return torch.inference_mode()


class OpenAIClipEncoder:
    name = "openai-clip"
    label = "OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器"
    IMAGE_MODEL = "sentence-transformers/clip-ViT-B-32"
    TEXT_MODEL = "sentence-transformers/clip-ViT-B-32-multilingual-v1"
    IMAGE_REVISION = "327ab6726d33c0e22f920c83f2ff9e4bd38ca37f"
    TEXT_REVISION = "58edf8cada9e398793dca955574a48cbb7f18be2"

    def __init__(self, device=None):
        from sentence_transformers import SentenceTransformer
        self.device = pick_device(device)
        self.text_model = SentenceTransformer(self.TEXT_MODEL, revision=self.TEXT_REVISION, device=self.device)
        self.image_model = SentenceTransformer(self.IMAGE_MODEL, revision=self.IMAGE_REVISION, device=self.device)
        self.dimension = self.text_model.get_sentence_embedding_dimension()
        self.cache_name = self.name
        self.fingerprint = [self.IMAGE_MODEL, self.IMAGE_REVISION, self.TEXT_MODEL, self.TEXT_REVISION]
        self.image_fingerprint = [self.IMAGE_MODEL, self.IMAGE_REVISION]

    def encode_texts(self, texts):
        if not texts:
            return np.zeros((0, self.dimension), dtype=np.float32)
        with inference():
            return normalize(self.text_model.encode(list(texts), batch_size=12, normalize_embeddings=True))

    def encode_images(self, images):
        if not images:
            return np.zeros((0, self.dimension), dtype=np.float32)
        with inference():
            return normalize(self.image_model.encode(list(images), batch_size=12, normalize_embeddings=True))


def traditional_to_simplified():
    # OpenCC t2s converter (the opencc-python-reimplemented package, or the official OpenCC package).
    import opencc
    for name in ("t2s", "t2s.json"):
        try:
            return opencc.OpenCC(name).convert
        except Exception:  # the two packages name the configuration differently
            continue
    raise RuntimeError("OpenCC 無法載入繁轉簡（t2s）設定。")


class ChineseClipEncoder:
    name = "chinese-clip"
    LABEL = "Chinese-CLIP ViT-B/16"
    MODEL = "OFA-Sys/chinese-clip-vit-base-patch16"
    REVISION = "36e679e65c2a2fead755ae21162091293ad37834"
    MAX_TEXT_TOKENS = 52  # the text length the model was trained with
    BATCH = 16

    def __init__(self, device=None, simplified=True):
        from transformers import ChineseCLIPModel, ChineseCLIPProcessor
        self.device = pick_device(device)
        self.model = ChineseCLIPModel.from_pretrained(self.MODEL, revision=self.REVISION).to(self.device).eval()
        self.processor = ChineseCLIPProcessor.from_pretrained(self.MODEL, revision=self.REVISION)
        self.convert = traditional_to_simplified() if simplified else None
        self.dimension = int(self.model.config.projection_dim)
        self.simplified = simplified
        self.cache_name = self.name if simplified else self.name + "-zh-hant"
        self.label = self.LABEL + "（" + ("文字轉簡體" if simplified else "文字維持繁體") + "）"
        self.fingerprint = [self.MODEL, self.REVISION, "t2s" if simplified else "as-is", self.MAX_TEXT_TOKENS]
        self.image_fingerprint = [self.MODEL, self.REVISION]

    def prepare(self, text):
        return self.convert(text) if self.convert else text

    def encode_texts(self, texts):
        texts = [self.prepare(text) for text in texts]
        rows = []
        for start in range(0, len(texts), self.BATCH):
            inputs = self.processor(text=texts[start:start + self.BATCH], return_tensors="pt", padding=True,
                                    truncation=True, max_length=self.MAX_TEXT_TOKENS)
            with inference():
                # Projection of the [CLS] hidden state, as ChineseCLIPModel.forward does. get_text_features reads
                # the pooler output instead, which this model does not have (it is None in transformers 4.57).
                hidden = self.model.text_model(**to_device(inputs, self.device))[0]
                rows.append(as_numpy(self.model.text_projection(hidden[:, 0, :])))
        return normalize(np.concatenate(rows)) if rows else np.zeros((0, self.dimension), dtype=np.float32)

    def encode_images(self, images):
        rows = []
        for start in range(0, len(images), self.BATCH):
            inputs = self.processor(images=list(images[start:start + self.BATCH]), return_tensors="pt")
            with inference():
                rows.append(as_numpy(self.model.get_image_features(**to_device(inputs, self.device))))
        return normalize(np.concatenate(rows)) if rows else np.zeros((0, self.dimension), dtype=np.float32)


class ChineseClipLargeEncoder(ChineseClipEncoder):
    name = "chinese-clip-large"
    LABEL = "Chinese-CLIP ViT-L/14"
    MODEL = "OFA-Sys/chinese-clip-vit-large-patch14"
    REVISION = "660941af70c6ff89ce658a1735404c0f3e536c38"


class ChineseClipMixEncoder:
    # Both Chinese-CLIP models. A vector is the two unit vectors side by side, scaled so that the similarity of two
    # mixed vectors is BASE_SHARE x (similarity of the base model) + (1 - BASE_SHARE) x (similarity of the large one).
    # Everything that works with one model (index, name prompts, unknown foods) therefore works with both.
    name = "chinese-clip-mix"
    BASE_SHARE = 0.3

    def __init__(self, device=None, simplified=True):
        self.parts = [ChineseClipEncoder(device, simplified), ChineseClipLargeEncoder(device, simplified)]
        self.scales = [self.BASE_SHARE ** 0.5, (1 - self.BASE_SHARE) ** 0.5]
        self.device = self.parts[0].device
        self.simplified = simplified
        self.dimension = sum(part.dimension for part in self.parts)
        self.cache_name = self.name if simplified else self.name + "-zh-hant"
        self.label = "Chinese-CLIP ViT-B/16 ＋ ViT-L/14（" + ("文字轉簡體" if simplified else "文字維持繁體") + "）"
        self.fingerprint = [self.BASE_SHARE, *(part.fingerprint for part in self.parts)]
        self.image_fingerprint = [self.BASE_SHARE, *(part.image_fingerprint for part in self.parts)]

    def join(self, vectors):
        return np.concatenate([scale * part for scale, part in zip(self.scales, vectors)], axis=1).astype(np.float32)

    def encode_texts(self, texts):
        return self.join([part.encode_texts(texts) for part in self.parts])

    def encode_images(self, images):
        return self.join([part.encode_images(images) for part in self.parts])


class SentenceEncoder:
    # Text-only sentence vectors (BGE small zh, MIT licence). The model reads Simplified Chinese, so the text is
    # converted first.
    name = "bge-small-zh"
    MODEL = "BAAI/bge-small-zh-v1.5"
    REVISION = "7999e1d3359715c523056ef9478215996d62a620"

    def __init__(self, device=None):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(self.MODEL, revision=self.REVISION, device=pick_device(device))
        self.convert = traditional_to_simplified()
        self.fingerprint = [self.MODEL, self.REVISION, "t2s"]

    def encode_texts(self, texts):
        with inference():
            return normalize(self.model.encode([self.convert(text) for text in texts], batch_size=16,
                                               normalize_embeddings=True))


def make_text_encoder(name, device=None):
    return SentenceEncoder(device) if name else None


CHINESE_CLIP = {encoder.name: encoder for encoder in (ChineseClipEncoder, ChineseClipLargeEncoder, ChineseClipMixEncoder)}


def make_encoder(name, device=None, simplified=None):
    # simplified only matters for the Chinese-CLIP models: True converts the text to Simplified Chinese, False keeps it as it is,
    # None reads config.json (chinese_clip_simplified).
    if name == "openai-clip":
        return OpenAIClipEncoder(device)
    if name in CHINESE_CLIP:
        if simplified is None:
            simplified = load_config()["chinese_clip_simplified"]
        return CHINESE_CLIP[name](device, simplified=simplified)
    raise ValueError(f"不支援的模型「{name}」，請用 {'、'.join(MODELS)}。")
