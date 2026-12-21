from algJaroWinkler import normalize_name

_CODES = {**dict.fromkeys("BFPV", "1"), **dict.fromkeys("CGJKQSXZ", "2"),
          **dict.fromkeys("DT", "3"), "L": "4", **dict.fromkeys("MN", "5"), "R": "6"}

def soundex(value: object) -> str:
    letters = "".join(ch for ch in normalize_name(value).upper() if ch.isalpha())
    if not letters:
        return ""
    first = letters[0]
    result, previous = first, _CODES.get(first, "")
    for char in letters[1:]:
        code = _CODES.get(char, "")
        if code and code != previous:
            result += code
        previous = code
        if len(result) == 4:
            break
    return (result + "000")[:4]

def compare_soundex(component1: object, component2: object) -> dict:
    code1, code2 = soundex(component1), soundex(component2)
    return {"component1": component1, "component2": component2,
            "soundex1": code1, "soundex2": code2,
            "matches": bool(code1 and code1 == code2)}
