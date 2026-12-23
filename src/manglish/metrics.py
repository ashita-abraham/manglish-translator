"""Translation scores.

chrF compares overlapping character sequences, so it is steadier than BLEU on
short sentences. Neither one understands meaning: read the outputs as well.
"""

import random

from sacrebleu.metrics import BLEU, CHRF


def _reference_streams(references: list[tuple[str, ...]]) -> list[list[str | None]]:
    """sacrebleu wants one list per reference position, padded with None."""
    width = max(len(r) for r in references)
    return [[r[i] if i < len(r) else None for r in references] for i in range(width)]


def chrf(predictions: list[str], references: list[tuple[str, ...]]) -> float:
    return CHRF().corpus_score(predictions, _reference_streams(references)).score


def bleu(predictions: list[str], references: list[tuple[str, ...]]) -> float:
    return BLEU().corpus_score(predictions, _reference_streams(references)).score


def chrf_interval(
    predictions: list[str],
    references: list[tuple[str, ...]],
    samples: int = 1000,
    seed: int = 0,
) -> tuple[float, float]:
    """95% bootstrap interval: how much chrF moves if the sentences change."""
    rng = random.Random(seed)
    n = len(predictions)
    scores = []
    for _ in range(samples):
        picks = [rng.randrange(n) for _ in range(n)]
        scores.append(chrf([predictions[i] for i in picks], [references[i] for i in picks]))
    scores.sort()
    return scores[int(0.025 * samples)], scores[int(0.975 * samples) - 1]
