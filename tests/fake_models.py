"""Stand-ins for torch and sentence-transformers so retrieval.py can be tested without the 1.7 GB models.

The fake encoder hashes characters into a vector, so texts and images that share words land near each other.
It checks the plumbing (shapes, ranking, explanations, conditions, HTTP), not CLIP quality.
"""

import contextlib
import hashlib
import sys
import types

import numpy as np

DIM = 64


def _vector(text):
    vector = np.zeros(DIM, dtype=np.float32)
    for char in text:
        vector[int(hashlib.md5(char.encode()).hexdigest(), 16) % DIM] += 1
    norm = np.linalg.norm(vector)
    return vector / norm if norm else vector


class FakeSentenceTransformer:
    def __init__(self, name, revision=None, device=None):
        self.name = name

    def get_sentence_embedding_dimension(self):
        return DIM

    def encode(self, items, batch_size=None, normalize_embeddings=True):
        rows = []
        for item in items:
            if isinstance(item, str):
                rows.append(_vector(item))
            else:
                small = np.asarray(item.convert("RGB").resize((4, 4))).astype(np.float32).ravel()
                vector = np.resize(small, DIM)
                rows.append(vector / (np.linalg.norm(vector) or 1))
        return np.stack(rows)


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
