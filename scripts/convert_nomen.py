#!/usr/bin/env python3
"""Convert compiled Nomen YAML batches (data/sources/nomen_*.yaml) into data/nomen.json.

Batch 1 review (2026-08-12): topic "alltag" was rejected as too A1/A2 for a
B2 dictionary and is excluded here until a replacement batch lands. Also
applies a known fix: `diskriminierung` was tagged plural: null but has a
real, common plural ("Diskriminierungen").
"""
import glob
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SOURCES = sorted(glob.glob(str(ROOT / "data" / "sources" / "nomen_*.yaml")))
DEST = ROOT / "data" / "nomen.json"

EXCLUDE_TOPICS = {"alltag"}  # batch1 alltag rejected, pending re-compile
MANUAL_FIXES = {
    "diskriminierung": {"plural": "Diskriminierungen"},
}


def main():
    raw_entries = []
    for src in SOURCES:
        with open(src, encoding="utf-8") as f:
            raw_entries.extend(yaml.safe_load(f))

    seen = set()
    entries = []
    skipped_topic = 0
    skipped_dupe = 0
    for raw in raw_entries:
        if raw["topic"] in EXCLUDE_TOPICS:
            skipped_topic += 1
            continue
        if raw["id"] in seen:
            skipped_dupe += 1
            continue
        seen.add(raw["id"])

        noun = dict(raw["noun"])
        if raw["id"] in MANUAL_FIXES:
            noun.update(MANUAL_FIXES[raw["id"]]["plural"] and
                        {"plural": MANUAL_FIXES[raw["id"]]["plural"]} or {})

        entries.append({
            "id": raw["id"],
            "wordType": "noun",
            "topic": raw["topic"],
            "persian": raw["persian"],
            "example": raw["example"],
            "noun": noun,
        })

    DEST.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Wrote {len(entries)} entries to {DEST} "
        f"(skipped {skipped_topic} 'alltag', {skipped_dupe} duplicates)"
    )


if __name__ == "__main__":
    main()
