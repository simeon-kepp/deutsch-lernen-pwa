#!/usr/bin/env python3
"""Convert the compiled B2-Verben HTML dictionary into data/verben.json.

Source has a data bug: ~341/400 example sentences carry a stray trailing
"N." (a leaked numbering artifact from list compilation, e.g. "...Innenstadt. 2.").
This script strips that artifact.
"""
import json
import re
import sys
from pathlib import Path

SRC = Path.home() / "Desktop/Downloads/B2_Woerterbuch_Mit_Persisch.html"
DEST = Path(__file__).resolve().parent.parent / "data" / "verben.json"

UMLAUT_MAP = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"})


def slugify(word):
    slug = word.lower().translate(UMLAUT_MAP)
    slug = re.sub(r"[^a-z0-9]+", "-", slug).strip("-")
    return slug


def clean_example(text):
    text = text.strip()
    text = re.sub(r"\s+\d+\.\s*$", "", text)
    return text.strip()


def main():
    content = SRC.read_text(encoding="utf-8")
    raw_entries = re.findall(r'<div class="entry">.*?</div>\s*</div>', content, re.S)

    entries = []
    for raw in raw_entries:
        infinitiv = re.search(r'<div class="infinitiv">Infinitiv:\s*(.*?)</div>', raw).group(1).strip()
        persian = re.search(r'<div class="persian">=\s*(.*?)</div>', raw).group(1).strip()
        praeteritum = re.search(r'<div class="conjugation praeteritum">Präteritum:\s*(.*?)</div>', raw).group(1).strip()
        partizip2 = re.search(r'<div class="conjugation partizip2">Partizip II:\s*(.*?)</div>', raw).group(1).strip()
        example_raw = re.search(r'<div class="example">(.*?)</div>', raw, re.S).group(1)
        example = clean_example(example_raw)

        entries.append({
            "id": slugify(infinitiv),
            "wordType": "verb",
            "topic": None,
            "persian": persian,
            "example": example,
            "verb": {
                "infinitiv": infinitiv,
                "praeteritum": praeteritum,
                "partizip2": partizip2,
            },
        })

    seen = set()
    deduped = []
    dropped = 0
    for e in entries:
        if e["id"] in seen:
            dropped += 1
            continue
        seen.add(e["id"])
        deduped.append(e)

    if dropped:
        print(
            f"NOTE: source contains duplicate verb entries (same infinitive listed "
            f"more than once). Kept first occurrence, dropped {dropped} duplicate "
            f"rows. {len(entries)} raw rows -> {len(deduped)} unique verbs.",
            file=sys.stderr,
        )

    DEST.write_text(json.dumps(deduped, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(deduped)} entries to {DEST}")


if __name__ == "__main__":
    main()
