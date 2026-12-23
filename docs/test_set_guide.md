# Test set guide

The test set decides whether every later result means anything, so it is written
and checked by a Malayalam speaker.

## Columns

| Column | Meaning |
|---|---|
| `id` | Unique number |
| `manglish` | The message as someone would really type it |
| `english` | A natural English translation |
| `english_alt` | A second valid translation (optional) |
| `category` | One of the categories below |
| `verified` | `yes` once a Malayalam speaker has checked the row |

## Categories (aim for about 20 each)

- `question`: everyday questions
- `statement`: plain statements
- `code_mixed`: Malayalam and English in one sentence
- `spelling`: unusual or shortened spellings of common words
- `idiom`: phrases that fail when translated word for word

## Rules

1. Write new sentences. Do not copy private chats or include real names or numbers.
2. Keep the spelling natural, including inconsistent spelling.
3. Translate the meaning, not each word.
4. Never train on these rows, or on near copies of them.
5. Do not edit a translation because a model did badly on it. Fix real errors only.
