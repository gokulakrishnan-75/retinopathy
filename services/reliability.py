import numpy as np
from config import Config


def evaluate_reliability(probabilities):
    """Compute top confidence, uncertainty (normalized Shannon entropy), and clinical reliability tier."""
    probs = np.clip(np.asarray(probabilities, dtype=np.float64), 1e-9, 1.0)
    probs = probs / np.sum(probs)
    confidence = float(np.max(probs))
    entropy = float(-np.sum(probs * np.log(probs)))
    max_entropy = float(np.log(len(probs)))
    uncertainty = float(entropy / max_entropy) if max_entropy > 0 else 0.0

    if confidence >= Config.HIGH_CONFIDENCE:
        tier = 'HIGH'
    elif confidence >= Config.MEDIUM_CONFIDENCE:
        tier = 'MEDIUM'
    else:
        tier = 'LOW'

    return {
        'confidence': round(confidence, 4),
        'uncertainty': round(uncertainty, 4),
        'tier': tier
    }
