"""
test_engine.py — Automated checks for engine.py against student_data.csv
"""

import sys
import engine
import pandas as pd

PASS = "PASS"
FAIL = "FAIL"
results = []


def check(name, condition, detail=""):
    status = PASS if condition else FAIL
    results.append((status, name, detail))
    if status == FAIL:
        print(f"  [FAIL] {name}: {detail}")


df = engine.load_data()

# ── TEST 1: No 'risk' wording anywhere in engine.py source ──────────────────
with open("engine.py") as f:
    src = f.read()

# Strip comments and string literals for wording checks
import re as _re
_code_only = _re.sub(r'#[^\n]*', '', src)           # remove inline comments
_code_only = _re.sub(r'""".*?"""', '', _code_only, flags=_re.DOTALL)  # remove docstrings
_code_only = _re.sub(r"'''.*?'''", '', _code_only, flags=_re.DOTALL)

check(
    "No 'risk' wording in engine.py",
    "risk" not in _code_only.lower(),
    "'risk' found in code (outside comments/docstrings)" if "risk" in _code_only.lower() else "",
)

# ── TEST 2: engine.py has zero Streamlit imports ─────────────────────────────
check(
    "No Streamlit imports in engine.py",
    "import streamlit" not in _code_only.lower(),
    "'import streamlit' found in engine.py" if "import streamlit" in _code_only.lower() else "",
)

# ── TEST 3: archetype column NOT used in flagging logic ─────────────────────
_arch_lines = [l for l in _code_only.splitlines() if "archetype" in l.lower()]
check(
    "archetype column not used in engine.py flagging logic",
    len(_arch_lines) == 0,
    f"archetype referenced in code: {_arch_lines}" if _arch_lines else "",
)

# ── TEST 4: Cold-start at 03-week — no channel flags, only floor/high-report ─
flagged_03, recovered_03, details_03 = engine.evaluate_cohort(df, "03-week")
cold_violations = [
    r for r in flagged_03
    if r["tier"] in ("High", "Moderate", "Soft")
    and not r.get("support_floor")
    and r.get("active_report_value", 0) < 5
]
check(
    "Cold-start (03-week): no channel flags except Support Floor / high teacher report",
    len(cold_violations) == 0,
    f"Unexpected flags: {[r['student_id'] for r in cold_violations]}",
)

# ── TEST 5: 03-week status = "Learning baseline" for non-flagged ─────────────
learning_baseline_students = [
    sid for sid, r in details_03.items()
    if r["tier"] is None and r["status"] != "Learning baseline"
]
check(
    "Cold-start (03-week): non-flagged status = 'Learning baseline'",
    len(learning_baseline_students) == 0,
    f"Wrong status: {learning_baseline_students}",
)

# ── TEST 6 & 7: 10-week run produces flagged students with reasons ───────────
flagged_10, recovered_10, details_10 = engine.evaluate_cohort(df, "10-week")
check(
    "10-week: at least 1 flagged student",
    len(flagged_10) >= 1,
    f"Flagged count: {len(flagged_10)}",
)
check(
    "10-week: all flagged students have non-empty reasons",
    all(len(r["reasons"]) > 0 for r in flagged_10),
    f"Empty reasons for: {[r['student_id'] for r in flagged_10 if not r['reasons']]}",
)

# ── TEST 8: 10-week sorted High > Moderate > Soft then priority_score ────────
tier_order = {"High": 3, "Moderate": 2, "Soft": 1}
tiers = [(tier_order.get(r["tier"], 0), r["priority_score"]) for r in flagged_10]
check(
    "10-week: flagged list sorted by tier desc then priority_score desc",
    tiers == sorted(tiers, reverse=True),
    f"Sort mismatch",
)

# ── TEST 9: 06-week produces flagged students ─────────────────────────────────
flagged_06, recovered_06, details_06 = engine.evaluate_cohort(df, "06-week")
check(
    "06-week: at least 1 flagged student",
    len(flagged_06) >= 1,
    f"Flagged count: {len(flagged_06)}",
)

# ── TEST 10: Recovery — if recovered students exist, they have flag_history ───
recovered_have_history = all(len(r["flag_history"]) > 0 for r in recovered_10)
# (OK if no recovered students — just means none recovered at week 10)
check(
    "10-week: recovered students have flag_history preserved",
    len(recovered_10) == 0 or recovered_have_history,
    f"Recovered without history: {[r['student_id'] for r in recovered_10 if not r['flag_history']]}",
)

# ── SUMMARY ──────────────────────────────────────────────────────────────────
print("\n=== EduBaseline Engine Test Summary ===")
for status, name, detail in results:
    mark = "✓" if status == PASS else "✗"
    print(f"  {mark} {name}")

passed = sum(1 for s, _, _ in results if s == PASS)
total = len(results)
print(f"\n{passed}/{total} checks passed.")

print("\n--- Flagged at 10-week ---")
for r in flagged_10:
    print(f"  [{r['tier']:8s}] {r['student_id']}  score={r['priority_score']:.1f}  reasons={r['reasons'][:1]}")

print(f"\nRecovered at 10-week: {[r['student_id'] for r in recovered_10]}")

if passed < total:
    sys.exit(1)
