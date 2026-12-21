from __future__ import annotations
import math

def normalize_name(value: object) -> str:
    if value is None:
        return ""
    return " ".join(str(value).casefold().split())

def jaro_similarity(name1: object, name2: object) -> float:
    a, b = normalize_name(name1), normalize_name(name2)
    if a == b:
        return 100.0
    if not a or not b:
        return 0.0
    radius = max(len(a), len(b)) // 2 - 1
    radius = max(0, radius)
    a_match, b_match = [False] * len(a), [False] * len(b)
    matches = 0
    for i, char in enumerate(a):
        for j in range(max(0, i-radius), min(i+radius+1, len(b))):
            if not b_match[j] and char == b[j]:
                a_match[i] = b_match[j] = True
                matches += 1
                break
    if not matches:
        return 0.0
    aa = [a[i] for i, hit in enumerate(a_match) if hit]
    bb = [b[i] for i, hit in enumerate(b_match) if hit]
    transpositions = sum(x != y for x, y in zip(aa, bb)) / 2
    return 100 * (matches/len(a) + matches/len(b) + (matches-transpositions)/matches) / 3

def jaro_winkler_similarity(name1: object, name2: object, *, prefix_scale: float = 0.1,
                            max_prefix: int = 4) -> float:
    a, b = normalize_name(name1), normalize_name(name2)
    if not 0 <= prefix_scale <= 0.25 or max_prefix < 0:
        raise ValueError("prefix_scale must be in [0, .25] and max_prefix nonnegative")
    jaro = jaro_similarity(a, b) / 100
    prefix = 0
    for x, y in zip(a[:max_prefix], b[:max_prefix]):
        if x != y:
            break
        prefix += 1
    return min(100.0, (jaro + prefix * prefix_scale * (1-jaro)) * 100)

def compare_full_names(name1: object, name2: object) -> dict:
    return {"name1": name1, "name2": name2,
            "similarity": round(jaro_winkler_similarity(name1, name2), 2),
            "technique": "full_name_jaro_winkler"}

def compare_components(component1: object, component2: object) -> dict:
    return {"component1": component1, "component2": component2,
            "similarity": round(jaro_winkler_similarity(component1, component2), 2)}
