"""
Classifier Model
Zero-shot topic classification using a local BART MNLI model (runs on CPU).
"""

from functools import lru_cache

from transformers import pipeline

from config import settings


@lru_cache(maxsize=1)
def _get_pipeline():
    return pipeline(
        "zero-shot-classification",
        model=settings.CLASSIFIER_MODEL,
        device=-1,  # CPU
    )


def load():
    """Loads the model into memory (call once at startup to avoid a slow first request)."""
    _get_pipeline()


def classify(text):
    """
    Classifies text into one of the candidate labels.
    Returns the pipeline result dict (labels sorted by score), or None on error.
    """
    try:
        return _get_pipeline()(
            text,
            candidate_labels=settings.CANDIDATE_LABELS,
            multi_label=False,
            hypothesis_template="This text is about {}.",
        )
    except Exception as e:
        print("[Local HF classify exception]", e)
        return None
