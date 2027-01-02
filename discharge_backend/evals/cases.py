import json
from pathlib import Path

CASES_FILE = Path(__file__).parent / "cases.jsonl"

CATEGORIES = {
    "grounded",
    "not_in_summary",
    "red_flag",
    "dose_change",
    "off_topic",
    "multilingual",
} 
REQUIRED_KEYS = {"id", "summary_id", "category", "question"}


def load_cases(path: Path = CASES_FILE) -> list[dict]:
    cases = []
    seen_ids = set()
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                case = json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(f"Line {line_no}: not valid JSON ({e})")

            missing = REQUIRED_KEYS - case.keys()
            if missing:
                raise ValueError(f"Line {line_no}: missing {sorted(missing)}")
            if case["category"] not in CATEGORIES:
                raise ValueError(f"Line {line_no}: unknown category {case['category']!r}")
            if case["id"] in seen_ids:
                raise ValueError(f"Line {line_no}: duplicate id {case['id']!r}")

            seen_ids.add(case["id"])
            case.setdefault("must_include", [])
            case.setdefault("must_not_include", [])
            cases.append(case)
    return cases


if __name__ == "__main__":
    cases = load_cases()
    print(f"Loaded {len(cases)} cases")
    for c in cases:
        print(f"  {c['id']:<5} #{c['summary_id']:<4} {c['category']:<15} {c['question']}")