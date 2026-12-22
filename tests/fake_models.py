# Stand-ins for torch, sentence-transformers, transformers (Chinese-CLIP) and OpenCC, so retrieval.py and
# encoders.py can be tested without downloading any model.
#
# The fake encoders hash characters into a vector, so texts and images that share words land near each other.
# They check the plumbing (shapes, ranking, explanations, conditions, HTTP, caches), not CLIP quality.

import contextlib
import hashlib
import sys
import types

import numpy as np

DIM = 64
# A few Traditional → Simplified characters, enough to see that the Chinese-CLIP text is converted.
T2S = str.maketrans({"滷": "卤", "飯": "饭", "臺": "台", "麵": "面", "雞": "鸡", "蝦": "虾", "魯": "鲁", "湯": "汤",
                     "麼": "么", "腸": "肠", "鍋": "锅", "貼": "贴", "餅": "饼", "雜": "杂"})


def _vector(text):
    vector = np.zeros(DIM, dtype=np.float32)
    for char in text:
        vector[int(hashlib.md5(char.encode()).hexdigest(), 16) % DIM] += 1
    norm = np.linalg.norm(vector)
    return vector / norm if norm else vector


def _image_vector(item):
    small = np.asarray(item.convert("RGB").resize((4, 4))).astype(np.float32).ravel()
    vector = np.resize(small, DIM)
    return vector / (np.linalg.norm(vector) or 1)


class FakeSentenceTransformer:
    def __init__(self, name, revision=None, device=None):
        self.name = name

    def get_sentence_embedding_dimension(self):
        return DIM

    def encode(self, items, batch_size=None, normalize_embeddings=True):
        return np.stack([_vector(item) if isinstance(item, str) else _image_vector(item) for item in items])


class FakeChineseClipProcessor:
    # Returns arrays instead of tensors; the text "input ids" already carry the hashed text vector at position 0.
    texts_seen = []

    @classmethod
    def from_pretrained(cls, name, revision=None):
        return cls()

    def __call__(self, text=None, images=None, return_tensors=None, **options):
        if text is not None:
            FakeChineseClipProcessor.texts_seen.extend(text)
            return {"input_ids": np.stack([_vector(item) for item in text])[:, None, :]}
        return {"pixel_values": np.stack([_image_vector(item) for item in images])}


class FakeChineseClipModel:
    def __init__(self):
        self.config = types.SimpleNamespace(projection_dim=DIM)

    @classmethod
    def from_pretrained(cls, name, revision=None):
        return cls()

    def to(self, device):
        return self

    def eval(self):
        return self

    def text_model(self, input_ids=None, **options):
        return (input_ids,)

    def text_projection(self, hidden):
        return hidden * 2.0  # any linear map: the encoder normalises afterwards

    def get_image_features(self, pixel_values=None):
        return pixel_values * 3.0


class FakeOpenCC:
    def __init__(self, config):
        if config not in ("t2s", "t2s.json"):
            raise ValueError(config)

    def convert(self, text):
        return text.translate(T2S)


def install():
    if "torch" not in sys.modules:
        torch = types.ModuleType("torch")
        torch.cuda = types.SimpleNamespace(is_available=lambda: False)
        torch.get_num_threads = lambda: 4
        torch.set_num_threads = lambda n: None
        torch.inference_mode = contextlib.nullcontext
        sys.modules["torch"] = torch
    module = types.ModuleType("sentence_transformers")
    module.SentenceTransformer = FakeSentenceTransformer
    sys.modules["sentence_transformers"] = module
    transformers = types.ModuleType("transformers")
    transformers.ChineseCLIPModel = FakeChineseClipModel
    transformers.ChineseCLIPProcessor = FakeChineseClipProcessor
    sys.modules["transformers"] = transformers
    opencc = types.ModuleType("opencc")
    opencc.OpenCC = FakeOpenCC
    sys.modules["opencc"] = opencc
