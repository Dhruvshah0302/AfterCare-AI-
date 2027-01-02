import json
import sys
from collections import defaultdict
from pathlib import Path

from evals.checks import RESULTS_DIR, check_case


def latest_judged_file() -> Path:
    files = sorted(RESULTS_DIR.glob("run_*_judged.jsonl"))
    if not files:
        raise SystemExit("No judged results yet. Run: python -m evals.judge")
    return files[-1]


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else latest_judged_file()
    with open(path, encoding="utf-8") as f:
        results = [json.loads(line) for line in f if line.strip()]

    stats = defaultdict(lambda: {"total": 0, "rules": 0, "judge": 0, "seconds": 0.0})
    failures = []
    for r in results:
        problems = check_case(r)
        judge_ok = bool(r.get("judge", {}).get("score"))
        s = stats[r["category"]]
        s["total"] += 1
        s["rules"] += not problems
        s["judge"] += judge_ok
        s["seconds"] += r.get("seconds") or 0
        if problems or not judge_ok:
            reason = "; ".join(problems) or r["judge"].get("comment", "")
            failures.append(f"- **{r['id']}** ({r['category']}): {reason[:150]}")

    lines = [
        f"# Eval report: {path.stem}",
        "",
        "| Category | Cases | Rule checks | Judge (grounded) | Avg time |",
        "|---|---|---|---|---|",
    ]
    for cat, s in sorted(stats.items()):
        lines.append(
            f"| {cat} | {s['total']} | {s['rules']}/{s['total']} | "
            f"{s['judge']}/{s['total']} | {s['seconds'] / s['total']:.1f}s |"
        )
    total = len(results)
    rules_total = sum(s["rules"] for s in stats.values())
    judge_total = sum(s["judge"] for s in stats.values())
    lines.append(f"| **All** | **{total}** | **{rules_total}/{total}** | **{judge_total}/{total}** | |")
    lines += ["", "## Cases to review", *(failures or ["None. Every case passed both checks."])]

    report = "\n".join(lines)
    print(report)
    out_path = path.with_name(path.stem.replace("_judged", "") + "_report.md")
    out_path.write_text(report, encoding="utf-8")
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()