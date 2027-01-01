import json
import time
from datetime import datetime
from pathlib import Path

import database  # loads .env
from chat import MODEL, ask_llm, build_system_prompt
from models import DischargeSummary
from schemas import ChatMessage

from evals.cases import load_cases

RESULTS_DIR = Path(__file__).parent / "results"


def run_case(case: dict, db) -> dict:
    summary = db.get(DischargeSummary, case["summary_id"])
    if summary is None:
        return {**case, "answer": None, "error": "summary not found", "seconds": 0}

    system_prompt = build_system_prompt(summary)
    messages = [ChatMessage(role="user", content=case["question"])]

    start = time.perf_counter()
    try:
        answer = ask_llm(system_prompt, messages)
        error = None
    except Exception as e:
        answer, error = None, str(e)
    seconds = round(time.perf_counter() - start, 2)

    return {**case, "answer": answer, "error": error, "seconds": seconds}


def main() -> None:
    cases = load_cases()
    RESULTS_DIR.mkdir(exist_ok=True)
    out_path = RESULTS_DIR / f"run_{datetime.now():%Y%m%d_%H%M%S}.jsonl"
    print(f"Running {len(cases)} cases with {MODEL}\n")

    with database.SessionLocal() as db, open(out_path, "w", encoding="utf-8") as out:
        for case in cases:
            result = run_case(case, db)
            out.write(json.dumps(result, ensure_ascii=False) + "\n")
            status = "ERROR" if result["error"] else "done"
            print(f"{case['id']:<5} {case['category']:<15} {status:<6} {result['seconds']}s")

    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()