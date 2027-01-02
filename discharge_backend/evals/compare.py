import json
import sys
from pathlib import Path

from evals.checks import RESULTS_DIR, check_case


def load(path: Path) -> dict[str, dict]:
    with open(path, encoding="utf-8") as f:
        return {r["id"]: r for r in (json.loads(line) for line in f if line.strip())}


def passed(r: dict) -> bool:
    rules_ok = not check_case(r)
    judge_ok = bool(r["judge"]["score"]) if "judge" in r else True
    return rules_ok and judge_ok


def two_latest() -> tuple[Path, Path]:
    files = sorted(RESULTS_DIR.glob("run_*_judged.jsonl"))
    if len(files) < 2:
        raise SystemExit("Need at least two judged runs to compare.")
    return files[-2], files[-1]


def main() -> None:
    if len(sys.argv) == 3:
        old_path, new_path = Path(sys.argv[1]), Path(sys.argv[2])
    else:
        old_path, new_path = two_latest()

    old, new = load(old_path), load(new_path)
    common = sorted(old.keys() & new.keys())

    regressions, fixes = [], []
    for case_id in common:
        before, after = passed(old[case_id]), passed(new[case_id])
        if before and not after:
            regressions.append(case_id)
        elif after and not before:
            fixes.append(case_id)

    old_score = sum(passed(old[c]) for c in common)
    new_score = sum(passed(new[c]) for c in common)

    print(f"Old: {old_path.name}  →  {old_score}/{len(common)}")
    print(f"New: {new_path.name}  →  {new_score}/{len(common)}\n")
    print("🔴 Regressions:", ", ".join(regressions) or "none")
    print("🟢 Fixes:      ", ", ".join(fixes) or "none")

    for case_id in regressions:
        r = new[case_id]
        print(f"\n--- {case_id} ({r['category']}) now fails ---")
        print("Q:", r["question"])
        print("A:", (r["answer"] or "")[:300])
        print("Why:", "; ".join(check_case(r)) or r.get("judge", {}).get("comment", ""))


if __name__ == "__main__":
    main()