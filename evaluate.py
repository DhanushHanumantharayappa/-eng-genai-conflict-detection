"""Build the results table for the report.

Reads outputs/pair{N}_{strategy}.json and gold/*pair{N}.json, checks the conflict
type automatically, and writes results.csv with empty columns for the two manual
judgements (claim correct? explanation score 1-5).

Usage: python evaluate.py
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).parent
OUT_DIR, GOLD_DIR = ROOT / "outputs", ROOT / "gold"
PAIRS = [1, 2, 3]


def load_gold(n: int) -> dict:
    matches = sorted(GOLD_DIR.glob(f"*pair{n}.json"))
    if not matches:
        raise FileNotFoundError(f"No gold file for pair {n} in {GOLD_DIR}")
    return json.loads(matches[0].read_text(encoding="utf-8"))


def main():
    rows = []
    for n in PAIRS:
        gold = load_gold(n)
        for path in sorted(OUT_DIR.glob(f"pair{n}_*.json")):
            res = json.loads(path.read_text(encoding="utf-8"))
            out = res.get("output") or {}
            model_type = (out.get("conflict_type") or "").strip()
            rows.append({
                "pair": n,
                "strategy": res["strategy"],
                "gold_type": gold["conflict_type"],
                "model_type": model_type,
                "type_correct": "yes" if model_type == gold["conflict_type"] else "no",
                "claim_correct": "",         # fill in manually (yes/no)
                "explanation_score": "",     # fill in manually (1-5)
                "notes": "" if res["valid_json"] else "INVALID JSON",
            })
    out_path = ROOT / "results.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        print(f"pair {r['pair']} | {r['strategy']:13s} | gold={r['gold_type']:28s} "
              f"model={r['model_type']:28s} type_correct={r['type_correct']}")
    print(f"\nWrote {out_path.name}. Fill in claim_correct and explanation_score by hand.")


if __name__ == "__main__":
    main()
