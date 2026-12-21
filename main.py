from __future__ import annotations
import argparse
import json
from functools import lru_cache
from pathlib import Path
import pandas as pd
from algJaroWinkler import compare_components, compare_full_names, normalize_name
from algSoundex import compare_soundex
from candidateFiltering import filter_candidates

# Normalisasi
def _normalize_record(record: dict | str) -> dict:
    if isinstance(record, str):
        return {"name": record}
    if not isinstance(record, dict):
        raise ValueError("Each sanctions record must be a name string or an object")
    result = dict(record)
    if not any(key in result for key in ("primary_name", "name")):
        raise ValueError("Each record must contain 'name' or 'primary_name'")
    return result

# Load Sanctions List Record
def load_records() -> list[dict]:
    path = Path(__file__).resolve().parent / "Data" / "dummy_sanctions.csv"
    if not path.is_file():
        raise FileNotFoundError(f"Sanctions CSV not found: {path}")
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    required = {"entity_id", "primary_name", "alias_names", "entity_type", "sanctions_list"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")
    records = []
    for row in frame.to_dict(orient="records"):
        row["alias_names"] = [alias.strip() for alias in row["alias_names"].split(";") if alias.strip()]
        records.append(row)
    return records

def _component_details(search: str, candidate: str, *, phonetic_weight: float) -> dict:
    left = normalize_name(search).split()
    right = normalize_name(candidate).split()
    # Maximum-weight one-to-one assignment, independent of token order. Unmatched
    # components contribute zero; no candidate token can be reused.
    pair_details = [[(compare_components(a, b), compare_soundex(a, b)) for b in right] for a in left]
    weights = [[(jw["similarity"] * (1-phonetic_weight) +
                 (100.0*phonetic_weight if sx["matches"] else 0.0)) / 100
                for jw, sx in row] for row in pair_details]
    @lru_cache(None)
    def assign(i: int, used: int):
        if i == len(left):
            return 0.0, ()
        best_score, best_pairs = assign(i+1, used)  # leave this input token unmatched
        for j in range(len(right)):
            if used & (1 << j):
                continue
            tail_score, tail_pairs = assign(i+1, used | (1 << j))
            score = tail_score + weights[i][j]
            if score > best_score:
                best_score, best_pairs = score, ((i, j),) + tail_pairs
        return best_score, best_pairs
    total, pairs = assign(0, 0)
    denominator = max(len(left), len(right), 1)
    matched_left, matched_right, explanation = set(), set(), []
    for i, j in pairs:
        jw, sx = pair_details[i][j]
        matched_left.add(i); matched_right.add(j)
        explanation.append({"input_component": left[i], "candidate_component": right[j],
                            "jaro_winkler_similarity": jw["similarity"],
                            "soundex": sx, "combined_component_score": round(weights[i][j]*100, 2)})
    explanation.extend({"input_component": token, "candidate_component": None,
                        "jaro_winkler_similarity": 0, "soundex": None,
                        "combined_component_score": 0} for i, token in enumerate(left) if i not in matched_left)
    explanation.extend({"input_component": None, "candidate_component": token,
                        "jaro_winkler_similarity": 0, "soundex": None,
                        "combined_component_score": 0} for j, token in enumerate(right) if j not in matched_right)
    return {"components": explanation, "composite_score": round(total/denominator*100, 2),
            "formula": f"maximum one-to-one assignment; mean over max(token counts); {100*(1-phonetic_weight):g}% Jaro-Winkler + {100*phonetic_weight:g}% Soundex-match indicator"}

def score_candidate(transaction_name: str, record: dict, *, phonetic_weight: float = 0.15,
                    match_threshold: float = 70) -> dict:
    if not 0 <= phonetic_weight <= 1:
        raise ValueError("phonetic_weight must be between 0 and 1")
    candidate_name = record.get("filtering", {}).get("matched_variant") or record.get("primary_name", record.get("name", ""))
    full = compare_full_names(transaction_name, candidate_name)
    parts = _component_details(transaction_name, candidate_name, phonetic_weight=phonetic_weight)
    winner = "Full-name Jaro-Winkler" if full["similarity"] >= parts["composite_score"] else "Name-part composite"
    final_score = max(full["similarity"], parts["composite_score"])
    filtering = record.get("filtering", {})
    return {"candidate_name": candidate_name,
            "entity_id": record.get("entity_id"), "entity_type": record.get("entity_type"),
            "sanctions_list": record.get("sanctions_list"),
            "is_match": final_score >= match_threshold,
            "filtering": {"eligible": True,
                          "first_letter_match": filtering.get("first_letter_match", False),
                          "edit_distance_similarity": filtering.get("edit_distance_similarity", 0)},
            "scores": {"full_name_jaro_winkler": full["similarity"],
                       "name_part_composite": parts["composite_score"],
                       "final_score": final_score,
                       "winning_technique": winner}}


def screen_name(transaction_name: str, records: list[dict], *, min_edit_similarity: float = 50,
                require_first_letter: bool = False, phonetic_weight: float = 0.15,
                match_threshold: float = 70) -> list[dict]:
    records = [_normalize_record(record) for record in records]
    candidates = filter_candidates(transaction_name, records, min_similarity=min_edit_similarity,
                                   require_first_letter=require_first_letter)
    results = [score_candidate(transaction_name, row, phonetic_weight=phonetic_weight,
                               match_threshold=match_threshold) for row in candidates]
    return sorted(results, key=lambda row: row["scores"]["final_score"], reverse=True)


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", nargs="?", help="Transaction name to screen")
    parser.add_argument("--min-edit-similarity", type=float, default=50)
    parser.add_argument("--require-first-letter", action="store_true", help="Can reduce recall")
    parser.add_argument("--phonetic-weight", type=float, default=.15)
    parser.add_argument("--match-threshold", type=float, default=70,
                        help="Threshold for is_match potential-match flag (default: 70)")
    args=parser.parse_args()
    if not args.name:
        parser.error("provide a transaction name")
    results=screen_name(args.name, load_records(), min_edit_similarity=args.min_edit_similarity,
                        require_first_letter=args.require_first_letter, phonetic_weight=args.phonetic_weight,
                        match_threshold=args.match_threshold)
    print(json.dumps({"transaction_name": args.name, "results": results}, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
