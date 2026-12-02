#!/usr/bin/env python3
"""Recompute inter-reviewer agreement (Cohen's kappa, PABAK, observed agreement).

Both screening stages used two independent, blinded reviewers. A record is
treated as *advanced* by a reviewer when that reviewer's decision is not
"exclude" (i.e. include or unclear). From the committed decision logs this
reconstructs the 2x2 table and the agreement statistics reported in the paper
(TA kappa 0.91, FT kappa 0.93). Deterministic; no clock or network.

Usage:
    python scripts/agreement.py [ta_all_records.csv] [ft_all_records.csv]
"""
import csv
import json
import sys

ROOT = __file__.rsplit("/scripts/", 1)[0]
DEF_TA = f"{ROOT}/data/screening/TA_screening_log_All_Records.csv"
DEF_FT = f"{ROOT}/data/screening/FT_screening_log_All_Records.csv"


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def advanced(value):
    return value.strip().lower() not in ("exclude", "excluded", "")


def stats(rows):
    n = len(rows)
    both_adv = sum(advanced(r["Reviewer A"]) and advanced(r["Reviewer B"]) for r in rows)
    both_exc = sum((not advanced(r["Reviewer A"])) and (not advanced(r["Reviewer B"])) for r in rows)
    a_only = sum(advanced(r["Reviewer A"]) and not advanced(r["Reviewer B"]) for r in rows)
    b_only = sum((not advanced(r["Reviewer A"])) and advanced(r["Reviewer B"]) for r in rows)

    observed = (both_adv + both_exc) / n
    pa_adv = (both_adv + a_only) / n
    pb_adv = (both_adv + b_only) / n
    expected = pa_adv * pb_adv + (1 - pa_adv) * (1 - pb_adv)
    kappa = (observed - expected) / (1 - expected)
    pabak = 2 * observed - 1
    return {
        "n": n,
        "both_advance": both_adv,
        "both_exclude": both_exc,
        "a_only_advance": a_only,
        "b_only_advance": b_only,
        "conflicts": a_only + b_only,
        "observed_agreement": round(observed, 4),
        "kappa": round(kappa, 3),
        "pabak": round(pabak, 3),
    }


def main(argv):
    ta_path = argv[0] if len(argv) > 0 else DEF_TA
    ft_path = argv[1] if len(argv) > 1 else DEF_FT
    result = {
        "title_abstract": stats(read_csv(ta_path)),
        "full_text": stats(read_csv(ft_path)),
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
