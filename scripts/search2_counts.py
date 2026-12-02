#!/usr/bin/env python3
"""Recompute the targeted "Search 2" (cell architectures) counts.

Search 2 ran five queries (Semantic Scholar x3, arXiv x2) and applied a keyword
filter that removed off-topic uses of "cell" (radio, battery, biological). The
committed candidates file holds the records that passed the filter, each tagged
with whether it was already seen in Search 1 (`seen_before`). The selected file
holds the records picked on title/abstract by the lead reviewer.

Deterministic function of the committed inputs. The raw pre-filter total (728)
is recorded in data/raw/search1/.. search logs, not regenerable offline (the API
result set changes over time); it is declared in osaudit.toml as an allowed,
cited number rather than recomputed here.

Usage:
    python scripts/search2_counts.py [candidates.json] [selected_academic.json]
"""
import json
import sys

ROOT = __file__.rsplit("/scripts/", 1)[0]
DEF_CAND = f"{ROOT}/data/raw/search2/candidates.json"
DEF_SEL = f"{ROOT}/data/raw/search2/selected_academic.json"

# Two systems papers added from targeted web searches after screening
# (Physalia and Shard Manager); a fixed editorial decision, not a query result.
ADDED_FROM_WEB = 2


def main(argv):
    cand_path = argv[0] if len(argv) > 0 else DEF_CAND
    sel_path = argv[1] if len(argv) > 1 else DEF_SEL
    candidates = json.load(open(cand_path, encoding="utf-8"))
    selected = json.load(open(sel_path, encoding="utf-8"))

    after_filter = len(candidates)
    new_not_in_search1 = sum(1 for c in candidates if not c.get("seen_before"))

    result = {
        "candidates_after_keyword_filter": after_filter,
        "new_not_in_search1": new_not_in_search1,
        "selected_on_title_abstract": len(selected),
        "added_from_web": ADDED_FROM_WEB,
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
