#!/usr/bin/env python3
"""Recompute the extraction/quality counts reported in the paper.

Reads every committed extraction record and the list of included studies, and
reports: the number of included studies (23), the number with a completed
extraction/quality appraisal ("fully analysed", 17), and the distribution of
the seven-item quality score (yes=1, partly=0.5, no=0 over Q1..Q7).

The high/medium/low *tiers* reported in the paper ("five high, six low") were a
holistic reviewer judgement and are not reproduced from a fixed threshold here;
the per-study scores are emitted for transparency. Deterministic; no clock.

Usage:
    python scripts/quality.py [extraction_dir] [included.json]
"""
import glob
import json
import os
import sys

ROOT = __file__.rsplit("/scripts/", 1)[0]
DEF_DIR = f"{ROOT}/data/extraction"
DEF_INCLUDED = f"{ROOT}/data/extraction/included.json"

SCORE = {"yes": 1.0, "partly": 0.5, "no": 0.0}


def main(argv):
    ext_dir = argv[0] if len(argv) > 0 else DEF_DIR
    inc_path = argv[1] if len(argv) > 1 else DEF_INCLUDED

    included = json.load(open(inc_path, encoding="utf-8"))
    files = sorted(glob.glob(os.path.join(ext_dir, "R*.json")))

    scores = {}
    for path in files:
        rec = json.load(open(path, encoding="utf-8"))
        q = rec.get("quality", {})
        s = sum(SCORE.get(str(q.get(k)).strip().lower(), 0.0)
                for k in q if k.startswith("Q"))
        scores[rec["id"]] = s

    result = {
        "studies_included": len(included),
        "studies_fully_analysed": len(files),
        "quality_scores": dict(sorted(scores.items())),
        "quality_score_max": 7,
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
