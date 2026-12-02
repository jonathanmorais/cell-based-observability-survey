#!/usr/bin/env python3
"""Recompute the PRISMA identification/screening counts reported in the paper.

Reads the committed raw search identification, the deduplication record, and the
title/abstract (TA) and full-text (FT) screening decision logs, and prints the
aggregate counts as a single JSON object on stdout. No clock or network is read,
so the output is a deterministic function of the committed inputs.

Usage:
    python scripts/prisma_counts.py \
        [identification.json] [duplicates.csv] [ta_all_records.csv] [ft_all_records.csv]
"""
import csv
import json
import sys
from collections import Counter

ROOT = __file__.rsplit("/scripts/", 1)[0]
DEF_IDENT = f"{ROOT}/data/raw/search1/identification.json"
DEF_DUP = f"{ROOT}/data/raw/search1/duplicates.csv"
DEF_TA = f"{ROOT}/data/screening/TA_screening_log_All_Records.csv"
DEF_FT = f"{ROOT}/data/screening/FT_screening_log_All_Records.csv"


def read_csv(path):
    # utf-8-sig strips the BOM the exporter writes on the first header cell.
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def main(argv):
    ident_path = argv[0] if len(argv) > 0 else DEF_IDENT
    dup_path = argv[1] if len(argv) > 1 else DEF_DUP
    ta_path = argv[2] if len(argv) > 2 else DEF_TA
    ft_path = argv[3] if len(argv) > 3 else DEF_FT

    ident = json.load(open(ident_path, encoding="utf-8"))
    identified_total = 0
    by_db = Counter()
    for f in ident["files"]:
        identified_total += f["records"]
        for db, n in f["databases"].items():
            by_db[db] += n

    dup_rows = read_csv(dup_path)
    # A duplicate group keeps one record (kept_as) and lists every member;
    # the number removed is members minus the number of distinct kept records.
    kept = {r["kept_as"] for r in dup_rows}
    duplicates_removed = len(dup_rows) - len(kept)

    ta = read_csv(ta_path)
    ta_decisions = Counter(r["Final decision"].strip().lower() for r in ta)
    ta_excluded_codes = Counter(
        r["Final code"].strip()
        for r in ta
        if r["Final decision"].strip().lower() == "exclude" and r["Final code"].strip()
    )

    ft = read_csv(ft_path)
    ft_decisions = Counter(r["Final decision"].strip().lower() for r in ft)

    records_screened = len(ta)
    advanced_include = ta_decisions.get("include", 0)
    reports_assessed = len(ft)
    studies_included = ft_decisions.get("include", 0)

    result = {
        "search1": {
            "identified_total": identified_total,
            "identified_arxiv": by_db.get("arXiv", 0),
            "identified_semantic_scholar": by_db.get("Semantic Scholar", 0),
            "duplicates_removed": duplicates_removed,
            "records_screened": records_screened,
            "records_excluded": ta_decisions.get("exclude", 0),
            "records_unclear": ta_decisions.get("unclear", 0),
            "advanced_include": advanced_include,
            "excluded_by_code": dict(sorted(ta_excluded_codes.items())),
            "reports_assessed": reports_assessed,
            "reports_excluded": reports_assessed - studies_included,
            "studies_included": studies_included,
        },
    }
    # Internal consistency: identified - duplicates must equal records screened.
    assert identified_total - duplicates_removed == records_screened
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
