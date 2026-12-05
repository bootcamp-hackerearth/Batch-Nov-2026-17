"""R-07 Model promotion.

Training the isolation forest is deferred (excluded for now). This module only
holds the promotion rule so the model registry (ModelVersion) can be used.
"""


def should_promote(candidate, current):
    """Promote only if recall at the false alarm budget is HIGHER than the
    current model's. Both are measured at the same false alarm rate (the
    budget), which is what ModelVersion.recall_at_budget stores.
    """
    if current is None:
        return True
    return candidate.recall_at_budget > current.recall_at_budget


def promote(candidate, current):
    """Apply the promotion rule and update the promoted flags."""
    if should_promote(candidate, current):
        if current is not None:
            current.promoted = False
        candidate.promoted = True
    return candidate.promoted
