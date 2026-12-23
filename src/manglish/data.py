"""Load and validate the hand-written test set."""

import csv
from dataclasses import dataclass
from pathlib import Path

CATEGORIES = {"question", "statement", "code_mixed", "spelling", "idiom"}


@dataclass(frozen=True)
class Example:
    id: str
    manglish: str
    references: tuple[str, ...]
    category: str
    verified: bool


def load_test_set(path: str | Path, include_unverified: bool = False) -> list[Example]:
    """Return the examples in a test set CSV, raising ValueError on bad rows."""
    examples: list[Example] = []
    seen_ids: set[str] = set()
    seen_text: set[str] = set()

    with open(path, newline="", encoding="utf-8-sig") as f:
        for line, raw in enumerate(csv.DictReader(f), start=2):
            row = {key: (raw.get(key) or "").strip() for key in
                   ("id", "manglish", "english", "english_alt", "category", "verified")}
            if not row["id"] or not row["manglish"] or not row["english"]:
                raise ValueError(f"line {line}: id, manglish and english are required")
            if row["category"] not in CATEGORIES:
                raise ValueError(f"line {line}: unknown category {row['category']!r}")
            if row["verified"].lower() not in {"yes", "no"}:
                raise ValueError(f"line {line}: verified must be yes or no")
            if row["id"] in seen_ids:
                raise ValueError(f"line {line}: duplicate id {row['id']}")
            text_key = row["manglish"].casefold()
            if text_key in seen_text:
                raise ValueError(f"line {line}: duplicate sentence {row['manglish']!r}")
            seen_ids.add(row["id"])
            seen_text.add(text_key)

            examples.append(Example(
                id=row["id"],
                manglish=row["manglish"],
                references=tuple(r for r in (row["english"], row["english_alt"]) if r),
                category=row["category"],
                verified=row["verified"].lower() == "yes",
            ))

    return [e for e in examples if e.verified or include_unverified]
