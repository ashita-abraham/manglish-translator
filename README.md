# Manglish Translator

Translating Manglish (Malayalam typed in English letters) into English.

> `nale varumo?` → *Will you come tomorrow?*

Manglish has no standard spelling and often mixes in English words. This project
measures how well existing models handle it, then tests whether a small fine-tuned
model can do better.

**Status:** building the test set. No results yet.

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
python -m manglish.evaluate --backend copy --include-unverified --out /tmp/manglish
```

Python 3.10 or newer. The last command only checks that the script runs.

## Evaluate a model

```bash
# Baseline: return the input unchanged
python -m manglish.evaluate --backend copy

# Open model (use a GPU notebook)
pip install -e ".[hf]"
python -m manglish.evaluate --backend hf --model Qwen/Qwen2.5-1.5B-Instruct

# Any OpenAI-compatible API (reads OPENAI_API_KEY)
pip install -e ".[api]"
python -m manglish.evaluate --backend api --model MODEL_NAME
```

Each run saves its scores and every translation to `results/`.

## How it is measured

- A hand-written test set checked by a Malayalam speaker ([guide](docs/test_set_guide.md))
- chrF as the main score with a 95% bootstrap interval, plus BLEU and speed
- Scores by category, to show where a model fails
- Test sentences are never used for training

## Roadmap

- [ ] 100 verified test sentences
- [ ] Baseline scores for open and commercial models
- [ ] Training data from public Malayalam datasets
- [ ] LoRA fine-tuning
- [ ] Error analysis and final comparison
- [ ] FastAPI and React demo
