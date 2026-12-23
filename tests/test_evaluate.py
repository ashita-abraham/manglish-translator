import pytest

from manglish.data import Example
from manglish.evaluate import evaluate
from manglish.metrics import chrf, chrf_interval
from manglish.translators import CopyTranslator, build_translator

EXAMPLES = [
    Example("1", "nale varumo?", ("Will you come tomorrow?", "Are you coming tomorrow?"),
            "question", True),
    Example("2", "meeting cancel aayi", ("The meeting got cancelled.",), "code_mixed", True),
]


class PerfectTranslator:
    def translate(self, text):
        return next(e.references[-1] for e in EXAMPLES if e.manglish == text)


def test_perfect_output_scores_100_using_either_reference():
    assert evaluate(PerfectTranslator(), EXAMPLES)["chrf"] == 100


def test_copy_baseline_scores_below_perfect():
    report = evaluate(CopyTranslator(), EXAMPLES)
    assert report["chrf"] < 60
    assert report["by_category"]["question"]["count"] == 1


def test_interval_is_repeatable_and_contains_the_score():
    predictions = [e.manglish for e in EXAMPLES]
    references = [e.references for e in EXAMPLES]
    low, high = chrf_interval(predictions, references)
    assert (low, high) == chrf_interval(predictions, references)
    assert low <= chrf(predictions, references) <= high


def test_empty_set_is_rejected():
    with pytest.raises(ValueError):
        evaluate(CopyTranslator(), [])


def test_model_name_is_required():
    with pytest.raises(ValueError, match="--model"):
        build_translator("hf", None)
