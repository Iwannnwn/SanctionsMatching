from algJaroWinkler import normalize_name

def levenshtein_distance(name1: object, name2: object) -> int:
    a, b = normalize_name(name1), normalize_name(name2)
    if len(a) > len(b):
        a, b = b, a
    row = list(range(len(a) + 1))
    for i, cb in enumerate(b, 1):
        current = [i]
        for j, ca in enumerate(a, 1):
            current.append(min(current[-1]+1, row[j]+1, row[j-1]+(ca != cb)))
        row = current
    return row[-1]

def edit_distance_similarity(name1: object, name2: object) -> float:
    a, b = normalize_name(name1), normalize_name(name2)
    longest = max(len(a), len(b))
    return 100.0 if longest == 0 else max(0.0, (1-levenshtein_distance(a, b)/longest)*100)

def first_letter_match(search_name: object, candidate_name: object) -> bool:
    a, b = normalize_name(search_name), normalize_name(candidate_name)
    return bool(a and b and a[0] == b[0])

def filter_candidates(search_name: object, records: list[dict], *,
                      min_similarity: float = 50.0,
                      require_first_letter: bool = False) -> list[dict]:
    if not 0 <= min_similarity <= 100:
        raise ValueError("min_similarity must be between 0 and 100")
    eligible = []
    for record in records:
        variants = [record.get("primary_name", record.get("name", ""))]
        aliases = record.get("alias_names", record.get("aliases", [])) or []
        if isinstance(aliases, str):
            aliases = [aliases]
        variants.extend(aliases)
        evidence = []
        for variant in variants:
            if variant is None:
                continue
            letter = first_letter_match(search_name, variant)
            similarity = edit_distance_similarity(search_name, variant)
            
            query_parts, variant_parts = normalize_name(search_name).split(), normalize_name(variant).split()
            used = set()
            part_scores = []
            for part in query_parts:
                options = [(edit_distance_similarity(part, other), index)
                           for index, other in enumerate(variant_parts) if index not in used]
                if options:
                    score, index = max(options)
                    used.add(index)
                    part_scores.append(score)
                else:
                    part_scores.append(0.0)
            component_similarity = sum(part_scores) / max(len(query_parts), len(variant_parts), 1)
            passes = max(similarity, component_similarity) >= min_similarity and (letter or not require_first_letter)
            evidence.append({"name": variant, "first_letter_match": letter,
                             "edit_distance_similarity": round(similarity, 2),
                             "component_edit_similarity": round(component_similarity, 2),
                             "eligible": passes})
        passing = [item for item in evidence if item["eligible"]]
        if passing:
            best = max(
                    passing,
                    key=lambda item: max(
                        item["edit_distance_similarity"],
                        item["component_edit_similarity"]
                    )
                )
            result = dict(record)
            result["filtering"] = {"eligible": True, "matched_variant": best["name"],
                                   "first_letter_match": best["first_letter_match"],
                                   "edit_distance_similarity": best["edit_distance_similarity"],
                                   "component_edit_similarity": best["component_edit_similarity"],
                                   "min_similarity": min_similarity,
                                   "first_letter_required": require_first_letter,
                                   "variant_evidence": evidence}
            eligible.append(result)
    return eligible
