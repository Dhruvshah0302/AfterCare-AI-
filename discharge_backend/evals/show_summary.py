import sys

import database  # loads .env
from models import DischargeSummary

SECTIONS = [
    "discharge_diagnosis",
    "discharge_medications",
    "discharge_instructions",
    "follow_up",
]


def show(summary_id: int) -> None:
    with database.SessionLocal() as db:
        summary = db.get(DischargeSummary, summary_id)
        if summary is None:
            print(f"No summary with id {summary_id}")
            return
        print(f"#{summary.id}  {summary.specialty} / {summary.condition_name}\n")
        for name in SECTIONS:
            text = getattr(summary, name) or "(not recorded)"
            print(f"--- {name} ---\n{text}\n")


if __name__ == "__main__":
    show(int(sys.argv[1]))