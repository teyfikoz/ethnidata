"""
EthniData ML Model Lazy Loader
Lazy-loads ONNX character-CNN from HuggingFace Hub.
Falls back to rule-based DB lookup if unavailable.
"""
from __future__ import annotations

import json
import logging
import string
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

HF_REPO = "teyfikoz/ethnidata-name-model"
CACHE_DIR = Path.home() / ".cache" / "ethnidata"
MAX_NAME_LEN = 24
CHARSET = string.ascii_lowercase + "'-. " + string.digits


def _rule_based_fallback(name: str) -> dict:
    """Delegate to the existing DB-backed predictor."""
    try:
        from .predictor import EthniData
        e = EthniData()
        result = e.predict_nationality(name)
        return {
            "country": result.get("country"),
            "country_name": result.get("country_name"),
            "confidence": result.get("confidence", 0.0),
            "source": "rule_based",
        }
    except Exception as exc:
        logger.debug("Rule-based fallback failed: %s", exc)
        return {"country": None, "confidence": 0.0, "source": "rule_based"}


class NameOriginModelLoader:
    """
    Lazy-loads the EthniData ONNX character-CNN from HuggingFace Hub.
    Falls back to rule-based DB if model unavailable.
    """

    def __init__(self):
        self._session = None
        self._meta: Optional[dict] = None
        self._char2idx: Optional[dict] = None
        self._countries: Optional[list] = None
        self._loaded = False

    def _try_load(self) -> bool:
        if self._loaded:
            return self._session is not None
        try:
            from huggingface_hub import hf_hub_download
            import onnxruntime as ort

            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            model_path = hf_hub_download(repo_id=HF_REPO, filename="name_origin.onnx", cache_dir=CACHE_DIR)
            meta_path = hf_hub_download(repo_id=HF_REPO, filename="metadata.json", cache_dir=CACHE_DIR)

            self._session = ort.InferenceSession(model_path)
            self._meta = json.loads(Path(meta_path).read_text())
            self._char2idx = self._meta["char2idx"]
            self._countries = self._meta["countries"]
            self._loaded = True
            logger.info("EthniData name-origin model loaded from HuggingFace Hub")
            return True
        except ImportError:
            logger.warning("onnxruntime or huggingface_hub not installed; using rule-based fallback")
        except Exception as exc:
            logger.warning("EthniData ML model unavailable (%s); using rule-based fallback", exc)
        self._loaded = True
        return False

    def _encode_name(self, name: str) -> list[int]:
        name = name.lower()[:MAX_NAME_LEN]
        ids = [self._char2idx.get(c, 0) for c in name]
        ids += [0] * (MAX_NAME_LEN - len(ids))
        return ids

    def predict(self, name: str, top_k: int = 5) -> dict:
        """
        Predict national origin for a name.
        Returns ML prediction if model loaded, else rule-based DB result.
        """
        if not self._try_load() or self._session is None:
            return _rule_based_fallback(name)

        try:
            import numpy as np

            ids = self._encode_name(name)
            x = np.array([ids], dtype=np.int64)
            inp = {self._session.get_inputs()[0].name: x}
            logits = self._session.run(None, inp)[0][0]  # shape (N_CLASSES,)

            # Softmax
            exp_logits = np.exp(logits - logits.max())
            probs = exp_logits / exp_logits.sum()

            top_idx = np.argsort(probs)[::-1][:top_k]
            top_5 = [{"country": self._countries[i], "confidence": round(float(probs[i]), 4)} for i in top_idx]

            return {
                "country": self._countries[top_idx[0]],
                "confidence": round(float(probs[top_idx[0]]), 4),
                "top_5": top_5,
                "source": "ml_model",
            }
        except Exception as exc:
            logger.warning("ML inference failed (%s); falling back to rule-based", exc)
            return _rule_based_fallback(name)
