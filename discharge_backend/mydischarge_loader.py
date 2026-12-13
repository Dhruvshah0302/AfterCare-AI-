"""
Load discharge-summary .txt files into MySQL: one row per file, one column per section.

Usage
-----
  Needs heading_rules.py in the same folder.
  Stores clinical content only: patient details, signatures, names of signers and dates are left out.

  Check first, without touching the database (writes a CSV you can open in Excel):
      python load_discharge_summaries.py path/to/txt_folder --dry-run preview.csv

  Load into MySQL:
      python load_discharge_summaries.py path/to/txt_folder --user root --password YOURPASS

Re-running is safe: rows are matched on file_name and updated, not duplicated.
"""
import argparse
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path


# ---------------------------------------------------------------------------
# 1. Heading -> column: keyword rules live in heading_rules.py
# ---------------------------------------------------------------------------
from heading_rules import classify_heading, is_real_heading, strip_signoff  # noqa: E402

# Bold sub-items inside a section, e.g. "- **Surgery (September 12, 2023):** ..."
SUBITEM_TO_COLUMN = {
    "surgery": "surgical_intervention", "surgical intervention": "surgical_intervention",
    "postoperative care": "post_operative_care", "post-operative care": "post_operative_care",
    "medications": "discharge_medications",  # used only inside discharge instructions
    "follow-up": "follow_up",
}

# When a file has no heading for a column, look for sentences that clearly belong to it
SENTENCE_RULES = {
    "physical_examination": r"\b(physical examination|on examination|upon examination|examination (revealed|showed))\b",
    "surgical_intervention": r"^(?=.*\b(underwent|was performed|were performed)\b)"
                             r"(?=.*\b(ORIF|reduction|fixation|surgery|\w+ectomy|\w+plasty|\w+otomy|stent)\b)",
    "post_operative_care": r"^(post-?operatively|post-?surgery|postoperatively|after (the )?surgery)\b",
}

COLUMNS = [
    "file_name", "specialty", "condition_name",
    "physical_examination", "diagnostic_studies", "treatment", "medications",
    "surgical_intervention", "post_operative_care", "follow_up", "prognosis",
    "discharge_instructions", "discharge_diagnosis", "discharge_medications", "discharge_summary",
    "history", "hospital_course", "other_sections", "inferred_columns", "clean_text",
]
SECTION_COLUMNS = COLUMNS[3:17]  # the text columns we report coverage for

HEADING_RE = re.compile(r"^\*\*(?P<title>[^*]+?):?\*\*:?\s*$")
KV_RE = re.compile(r"^\s*(?:-\s*)?(?:\*\*)?(?P<key>[A-Za-z][A-Za-z /]{0,30}?)(?:\*\*)?:(?:\*\*)?\s+(?P<value>.+?)\s*$")
SUBITEM_RE = re.compile(r"^\s*-\s*\*\*(?P<label>[^*:]+?)(?:\s*\([^)]*\))?:\*\*\s*(?P<text>.+)$")
PLACEHOLDER_RE = re.compile(r"\[.*?\]|MM/DD/YYYY", re.I)


# ---------------------------------------------------------------------------
# 2. Parsing helpers
# ---------------------------------------------------------------------------
def read_text(path: Path) -> str:
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


def split_sections(text: str):
    """Return (lines before the first heading, [(heading, body_text), ...])."""
    preamble, sections, current = [], [], None
    for line in text.splitlines():
        m = HEADING_RE.match(line.strip())
        if m and is_real_heading(m["title"]):
            title = m["title"].strip()
            if title.lower() == "patient discharge summary":
                continue
            current = [title, []]
            sections.append(current)
        elif current is None:
            preamble.append(line)
        else:
            current[1].append(line)
    return preamble, [(t, "\n".join(b).strip()) for t, b in sections]


def header_value(lines, keys):
    """Find 'Key: value' in header lines, e.g. 'Admission Date: April 12, 2023'."""
    for line in lines:
        m = KV_RE.match(line)
        if m and m["key"].strip().lower() in keys:
            value = m["value"].replace("**", "").strip()
            return None if PLACEHOLDER_RE.search(value) else value
    return None


def sentences(text: str):
    """Split into sentences, one line (paragraph or bullet) at a time."""
    for line in text.splitlines():
        protected = re.sub(r"\b(Dr|Mr|Mrs|Ms|vs|approx)\.", r"\1<DOT>", line.strip())
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", protected):
            if s:
                yield s.replace("<DOT>", ".").strip()


def add(row: dict, column: str, text: str, label: str | None = None):
    """Put text into a column; if the column already has text, append it."""
    if not text:
        return
    if label:
        text = f"{label}:\n{text}"
    row[column] = f"{row[column]}\n\n{text}" if row.get(column) else text


# ---------------------------------------------------------------------------
# 3. One file -> one row
# ---------------------------------------------------------------------------
def parse_file(path: Path, headings_seen) -> dict:
    text = read_text(path)
    preamble, sections = split_sections(text)
    row = {c: None for c in COLUMNS}

    # File name: <specialty>_<condition words>_<number>.txt
    parts = path.stem.split("_")
    if parts[:2] == ["infectious", "diseases"]:
        row["specialty"], cond = "infectious_diseases", parts[2:-1]
    else:
        row["specialty"], cond = parts[0], parts[1:-1]
    row["condition_name"] = " ".join(cond) or None
    row["file_name"] = path.name

    # Classify every heading once, and cut sign-off lines (names, dates) off the end of each section
    classified = [(title, strip_signoff(body), classify_heading(title)) for title, body in sections]

    # Header key-value lines live before the first heading or in header-type sections
    header_lines = list(preamble)
    for title, body, column in classified:
        if column == "_header":
            header_lines += body.splitlines()
        else:  # e.g. "**Primary Diagnosis:** X" sitting between sections
            header_lines += [l for l in body.splitlines() if l.strip().startswith("**")]

    dx = header_value(header_lines, {"discharge diagnosis", "diagnosis at discharge", "primary diagnosis", "diagnosis"})
    if dx:
        row["discharge_diagnosis"] = dx

    # Sections -> columns
    for title, body, column in classified:
        headings_seen[title][column] += 1
        if column in ("_header", "_signature"):
            continue  # who / when: not stored
        if column is None:
            add(row, "other_sections", body, label=title)  # unknown heading: kept, with its title
            continue
        if column == "discharge_diagnosis" and dx:
            continue  # header already gave a clean one-line diagnosis
        add(row, column, body, label=title if column in ("history", "discharge_instructions") else None)

    # Bold sub-items, e.g. "- **Surgery (Sep 12):** ..." inside "Treatment Overview"
    for title, body, heading_column in classified:
        in_instructions = heading_column == "discharge_instructions"
        for line in body.splitlines():
            m = SUBITEM_RE.match(line)
            if not m:
                continue
            column = SUBITEM_TO_COLUMN.get(m["label"].strip().lower())
            if column in ("discharge_medications", "follow_up") and not in_instructions:
                continue
            if column and not row[column]:
                row[column] = m["text"].strip()

    # Sentence rules for columns that are still empty
    inferred = []
    narrative = "\n".join(b for t, b, c in classified if c not in ("_header", "_signature"))
    for column, pattern in SENTENCE_RULES.items():
        if row[column]:
            continue
        hits = [s for s in sentences(narrative) if re.search(pattern, s, re.I)]
        if hits:
            row[column] = " ".join(hits)
            inferred.append(column)
    row["inferred_columns"] = ",".join(inferred) or None

    # Clean up markdown: bold markers, and a lone "- " bullet on one-line values
    for c in SECTION_COLUMNS + ["other_sections"]:
        if row[c]:
            value = row[c].replace("**", "").strip()
            if "\n" not in value:
                value = re.sub(r"^[-*•]\s+", "", value)
            row[c] = value or None

    # clean_text: every clinical section with its heading, without patient details or sign-offs
    row["clean_text"] = "\n\n".join(
        f"{title}:\n{body}".replace("**", "") for title, body, column in classified
        if column not in ("_header", "_signature") and body
    )
    return row


# ---------------------------------------------------------------------------
# 4. Output: CSV preview or MySQL
# ---------------------------------------------------------------------------
def write_csv(rows, out_path):
    with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def load_mysql(rows, args):
    import mysql.connector  # pip install mysql-connector-python

    conn = mysql.connector.connect(host=args.host, port=args.port, user=args.user,
                                   password=args.password, database=args.database)
    placeholders = ", ".join(["%s"] * len(COLUMNS))
    updates = ", ".join(f"{c} = VALUES({c})" for c in COLUMNS if c != "file_name")
    sql = (f"INSERT INTO discharge_summaries ({', '.join(COLUMNS)}) VALUES ({placeholders}) "
           f"ON DUPLICATE KEY UPDATE {updates}")
    with conn.cursor() as cur:
        for i in range(0, len(rows), 100):  # insert in batches of 100
            batch = rows[i:i + 100]
            cur.executemany(sql, [tuple(r[c] for c in COLUMNS) for r in batch])
        conn.commit()
        cur.execute("SELECT COUNT(*) FROM discharge_summaries")
        total = cur.fetchone()[0]
    conn.close()
    print(f"Loaded {len(rows)} files. Table now has {total} rows.")


def report(rows, headings_seen):
    n = len(rows)
    print(f"\nParsed {n} files. Column coverage (files with text in that column):")
    for c in SECTION_COLUMNS:
        filled = sum(1 for r in rows if r[c])
        inferred = sum(1 for r in rows if r["inferred_columns"] and c in r["inferred_columns"].split(","))
        note = f"  ({inferred} from sentences)" if inferred else ""
        print(f"  {c:24} {filled:4}/{n}  {'#' * round(20 * filled / n) if n else ''}{note}")
    unmapped = Counter({t: cols[None] for t, cols in headings_seen.items() if cols.get(None)})
    if unmapped:
        print("\nHeadings no rule matched (kept in other_sections). Add a keyword in heading_rules.py if needed:")
        for title, count in unmapped.most_common():
            print(f"  {count:4}  {title}")
    else:
        print("\nEvery heading matched a rule.")


def write_heading_report(headings_seen, out_path):
    """One line per distinct heading -> where it went. Open in Excel to review the rules."""
    with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["heading", "column", "files"])
        for title, cols in sorted(headings_seen.items(), key=lambda kv: -sum(kv[1].values())):
            for column, count in cols.items():
                w.writerow([title, column or "(unmatched)", count])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--dry-run", metavar="CSV", help="write a CSV preview instead of loading MySQL")
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--port", type=int, default=3306)
    ap.add_argument("--user", default="root")
    ap.add_argument("--password", default="")
    ap.add_argument("--database", default="patient_db")
    args = ap.parse_args()

    files = sorted(args.folder.glob("*.txt"))
    if not files:
        raise SystemExit(f"No .txt files found in {args.folder}")
    headings_seen = defaultdict(Counter)  # heading -> {column: count}
    rows = [parse_file(p, headings_seen) for p in files]
    report(rows, headings_seen)

    if args.dry_run:
        write_csv(rows, args.dry_run)
        write_heading_report(headings_seen, "heading_report.csv")
        print(f"\nPreview written to {args.dry_run}; heading -> column review in heading_report.csv")
    else:
        load_mysql(rows, args)


if __name__ == "__main__":
    main()
