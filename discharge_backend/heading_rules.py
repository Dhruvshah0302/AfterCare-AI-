"""
Classify a section heading into a database column using KEYWORD RULES
instead of an exact list of spellings.

classify_heading("Physical Examination upon Admission")  -> "physical_examination"
classify_heading("Follow-up and Prognosis")              -> "follow_up"   (first topic named wins)
classify_heading("Physician's Signature")                -> "_signature"  (dropped)
classify_heading("Admission Details")                    -> "_header"     (dropped; only read for the diagnosis)
"""
import re

# ---------------------------------------------------------------------------
# Step 1: headings that are NOT clinical content (who / when). Checked first; these sections are dropped.
# ---------------------------------------------------------------------------
SIGNATURE_RULE = re.compile(
    r"signature|sign[\s-]?off|\bsigned\b|\b(prepared|provided|approved|reviewed|dictated|completed|"
    r"authored|written|summary|signed) by\b|coordinat|acknowledg|patient understanding|"
    r"contact information|emergency contact|^date\b|"
    r"^(physician|doctor)s?$|^(attending|admitting|discharging|consulting|treating) (physician|doctor|consultant)s?$|"
    r"^note\b|\bnote:|end of (discharge )?summary|synthetic|placeholder|"
    r"(unit|department)$"
)
HEADER_RULE = re.compile(
    r"^patient (information|details)$|^personal information$|^admission (details|information)$|"
    r"^discharge information$|^hospital$|^admitting department$"
)

# ---------------------------------------------------------------------------
# Step 2: topic rules. A heading can name two topics ("Follow-up and Prognosis").
# We pick the topic whose keyword appears EARLIEST in the heading.
# If two rules match at the same position, the one listed first wins,
# so specific phrases are listed before general words.
# ---------------------------------------------------------------------------
TOPIC_RULES = [
    # --- specific phrases first ---
    ("discharge_medications", r"discharge medication|medications? (provided |prescribed |and dosages )?(at|on|upon) discharge|prescriptions?"),
    ("history",               r"medications? (on|at|prior to|upon) admission|admi(ssion|tting) diagnosis|diagnosis at admission|admission summary|admission notes"),
    ("discharge_diagnosis",   r"discharge diagnosis|diagnosis at discharge|final diagnosis|primary diagnosis|^diagnosis$"),
    ("discharge_summary",     r"condition at discharge|discharge condition|status at discharge|^summary$|summary and (plan|recommendations)|clinical summary|conclusion"),
    ("hospital_course",       r"summary of hospital (stay|course)|hospital course|course (in|of) (the )?hospital|hospital stay|emergency department course"),
    ("discharge_instructions", r"complications? screening|screening (for|and management of) complications"),
    ("post_operative_care",   r"post[\s-]?op"),
    ("diagnostic_studies",    r"initial (assessment|evaluation)|cardiac and vascular evaluation"),
    ("follow_up",             r"long[\s-]?term management"),
    # --- general topic words ---
    ("physical_examination",  r"physical exam|examination|clinical findings|vital signs|admission findings|nihss|significant findings"),
    ("diagnostic_studies",    r"diagnos(tic|tics|is)\b|investigation|laborator|imaging|radiolog|\btests?\b|work[\s-]?up|findings|results"),
    ("surgical_intervention", r"\bsurg|\boperation\b|\bprocedures?\b"),
    ("medications",           r"medications?\b|medication management"),
    ("treatment",             r"treatment|management|intervention|therap|rehabilitation|splinting|recovery"),
    ("follow_up",             r"follow[\s-]?up|outpatient|referrals?|appointment|reassessment|adjustments"),
    ("prognosis",             r"prognosis|outcomes?"),
    ("discharge_instructions", r"instruction|precaution|warning|alerts|education|counsel|lifestyle|diet|activity|"
                               r"prevent|vaccin|immuni|screening|recommendation|special considerations|"
                               r"emergency plan|discharge plan"),
    ("history",               r"history|presenting|presentation|reason for admission|chief complaint|allergies|"
                              r"medical journey"),
    ("hospital_course",       r"progress|response to treatment|complications|consultations|physician's notes|monitoring"),
]
TOPIC_RULES = [(col, re.compile(pat)) for col, pat in TOPIC_RULES]


def normalize(heading: str) -> str:
    h = heading.lower().replace("’", "'")          # curly apostrophe -> straight
    h = re.sub(r"^\s*\d+[.)]\s*", "", h)                # "1. Summary of Hospital Stay" -> "summary of ..."
    h = re.sub(r"\([^)]*\)", "", h)                     # drop "(Upon Admission)"
    h = h.strip(" []:")
    return re.sub(r"\s+", " ", h)


def classify_heading(heading: str) -> str | None:
    h = normalize(heading)
    if HEADER_RULE.search(h):
        return "_header"
    if SIGNATURE_RULE.search(h):
        return "_signature"
    best = None  # (position, rule_order, column)
    for order, (column, pattern) in enumerate(TOPIC_RULES):
        m = pattern.search(h)
        if m and (best is None or (m.start(), order) < best[:2]):
            best = (m.start(), order, column)
    return best[2] if best else None


# A bold line that is really a date, a doctor's name, or "Date: ..." is content, not a heading
NOT_A_HEADING = re.compile(
    r"^(january|february|march|april|may|june|july|august|september|october|november|december)\b|"
    r"^\d{1,2}[/-]\d{1,2}|^dr\.|^date:", re.I
)


def is_real_heading(title: str) -> bool:
    return not NOT_A_HEADING.search(title.strip())


# Sign-off lines at the END of a section with no heading of their own, e.g.
#   Dr. Jane Smith, MD / Neurology Department / City General Hospital / October 24, 2023
SIGNOFF_LINE = re.compile(
    r"^(dr\.?\s|.*,\s*(md|m\.d\.|do|mbbs)\b|\[.*\]$|date\b|"
    r"(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2},?\s+\d{4}$|"
    r"\d{1,2}/\d{1,2}/\d{2,4}$)",
    re.I,
)
# "Neurology Department", "City General Hospital": short Title-Case lines naming a place
SHORT_PLACE_LINE = re.compile(r"^([A-Z][\w'&.-]*\s*){1,5}$")
PLACE_WORD = re.compile(r"(department|unit|hospital|medical center|clinic|ward)$", re.I)


def strip_signoff(text: str) -> str:
    """Remove trailing signature/date lines from the end of a section."""
    lines = text.rstrip().splitlines()
    while lines:
        last = lines[-1].replace("**", "").strip(" -*")
        short = len(last.split()) <= 6
        is_place = SHORT_PLACE_LINE.match(last) and PLACE_WORD.search(last)
        if not last or (short and (SIGNOFF_LINE.search(last) or is_place)):
            lines.pop()
        else:
            break
    return "\n".join(lines).strip()
