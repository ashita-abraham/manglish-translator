"""Score a translator on the test set.

Example: python -m manglish.evaluate --backend copy
"""

import argparse
import json
import re
import statistics
import time
from pathlib import Path

from manglish.data import Example, load_test_set
from manglish.metrics import bleu, chrf, chrf_interval
from manglish.translators import Translator, build_translator


def evaluate(translator: Translator, examples: list[Example]) -> dict:
    if not examples:
        raise ValueError("no examples to evaluate")

    rows, seconds = [], []
    for example in examples:
        start = time.perf_counter()
        prediction = translator.translate(example.manglish)
        seconds.append(time.perf_counter() - start)
        rows.append({
            "id": example.id,
            "category": example.category,
            "manglish": example.manglish,
            "references": list(example.references),
            "prediction": prediction,
        })

    predictions = [r["prediction"] for r in rows]
    references = [e.references for e in examples]
    low, high = chrf_interval(predictions, references)

    by_category = {}
    for category in sorted({e.category for e in examples}):
        picks = [i for i, e in enumerate(examples) if e.category == category]
        by_category[category] = {
            "count": len(picks),
            "chrf": round(chrf([predictions[i] for i in picks],
                               [references[i] for i in picks]), 1),
        }

    return {
        "count": len(examples),
        "unverified_count": sum(not e.verified for e in examples),
        "chrf": round(chrf(predictions, references), 1),
        "chrf_95_interval": [round(low, 1), round(high, 1)],
        "bleu": round(bleu(predictions, references), 1),
        "median_seconds": round(statistics.median(seconds), 3),
        "by_category": by_category,
        "outputs": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=["copy", "hf", "api"], required=True)
    parser.add_argument("--model", help="model name, for the hf and api backends")
    parser.add_argument("--data", default="data/test_set.csv")
    parser.add_argument("--out", default="results")
    parser.add_argument("--include-unverified", action="store_true",
                        help="also score unchecked rows; for trying the script only")
    args = parser.parse_args()

    examples = load_test_set(args.data, args.include_unverified)
    if not examples:
        parser.error("no verified rows yet: check your translations and set verified "
                     "to yes, or pass --include-unverified to try the script")
    try:
        translator = build_translator(args.backend, args.model)
    except (ValueError, RuntimeError) as error:
        parser.error(str(error))

    report = {"backend": args.backend, "model": args.model, **evaluate(translator, examples)}
    name = re.sub(r"[^A-Za-z0-9.-]+", "_", args.model or args.backend)
    path = Path(args.out) / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    low, high = report["chrf_95_interval"]
    print(f"{name}: chrF {report['chrf']} (95% interval {low} to {high}), "
          f"BLEU {report['bleu']}, {report['median_seconds']}s per sentence, "
          f"n={report['count']}")
    for category, score in report["by_category"].items():
        print(f"  {category:<11} chrF {score['chrf']:>5}  n={score['count']}")
    if report["unverified_count"]:
        print(f"Warning: {report['unverified_count']} unverified rows. Do not report these scores.")
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
