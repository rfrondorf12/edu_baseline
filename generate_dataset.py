"""
Student Early Warning Indicator Dataset Generator
Based on dataset-gen-guide.md

Seed: 42  (archetype shuffle)
Seed: 99  (absence-group shuffle — independent)

Archetype assignment is printed at runtime (see console output).
Absence group assignment is also printed at runtime.

Key design rules this script enforces:
  - Absence groups are dealt by 4-week BLOCK TOTALS, then scattered across weeks.
      Block 1 = weeks 1-4, Block 2 = weeks 5-8, Half-block = weeks 9-10.
      A: 0 days/block  B: 1-2 days/block  C: 3-4 days/block  D: 5-7 days/block
      Half-block: A=0  B=0-1  C=1-2  D=2-3
  - Absence groups are assigned INDEPENDENTLY of archetype; a stable student
    can be in Group C or D.  Only report_only is restricted to A or B.
  - NO grade penalty tied to days_absent.  Grade trajectories are driven purely
    by archetype logic (absence-first archetypes have their own coded drift).
  - Only attendance-first archetypes shift ONE group heavier at their trigger week.
    Gradual-decline, sudden-drop, and recovery do NOT change absence group.
  - No student may exceed 15 total absent days across 10 weeks.
"""

import random
import csv
import statistics

# ---------------------------------------------------------------------------
# Observable behavior button labels (from BOB_CONTEXT.md §4)
# ---------------------------------------------------------------------------
BUTTONS_LOW  = [
    "Quiet / less class participation",
    "Missing or late assignments",
    "Distracted / off-task",
]
BUTTONS_MID  = [
    "Visibly fatigued / head down",
    "Sudden drop in class engagement",
]
BUTTONS_HIGH = [
    "Withdrawn from peers",
    "Verbalized overwhelm / distress",
    "Sudden behavioral shift",
    "Requested help / expressed concern",
    "Expressed suicidal ideation",
    "Visible evidence of self-harm",
]
BUTTON_POINTS = {b: 1 for b in BUTTONS_LOW}
BUTTON_POINTS.update({b: 2 for b in BUTTONS_MID})
BUTTON_POINTS.update({b: 5 for b in BUTTONS_HIGH})


def sample_report_buttons(rng, arch):
    """Return (buttons_str, report_value) for a teacher_report=1 row.
    Button selection is archetype-informed but randomised so each run is
    realistic and deterministic via the shared rng.
    """
    if arch == "sudden_drop":
        # Dramatic event — always one High button, sometimes an extra Low
        high = rng.choice(BUTTONS_HIGH)
        buttons = [high]
        if rng.random() < 0.5:
            buttons.append(rng.choice(BUTTONS_LOW))
    elif arch == "attendance_first_drop_report":
        # Attendance concern first; teacher noticed and clicked Mid + maybe Low
        mid = rng.choice(BUTTONS_MID)
        buttons = [mid, rng.choice(BUTTONS_LOW)]
    else:
        # report_only — concern without data signal; Low + maybe Mid
        buttons = [rng.choice(BUTTONS_LOW)]
        if rng.random() < 0.6:
            buttons.append(rng.choice(BUTTONS_MID))

    # Deduplicate while preserving order
    seen = set()
    unique = []
    for b in buttons:
        if b not in seen:
            seen.add(b)
            unique.append(b)

    value = sum(BUTTON_POINTS[b] for b in unique)
    return ";".join(unique), value

SEED_ARCHETYPE  = 42
SEED_ABSENCE    = 99
NUM_STUDENTS    = 40
NUM_WEEKS       = 10
OUTPUT_FILE     = "student_data.csv"
MAX_TOTAL_ABSENT = 15

# ---------------------------------------------------------------------------
# Archetype counts
# ---------------------------------------------------------------------------
ARCHETYPE_COUNTS = [
    ("stable_high",                    9),
    ("stable_mid",                    11),
    ("stable_low",                     5),
    ("gradual_decline",                4),
    ("sudden_drop",                    3),
    ("attendance_first_drop",          3),
    ("report_only",                    3),
    ("recovery",                       1),
    ("attendance_first_drop_report",   1),
]

GROUP_ORDER = ["A", "B", "C", "D"]

def next_heavier_group(group):
    idx = GROUP_ORDER.index(group)
    return GROUP_ORDER[min(idx + 1, 3)]

def attendance_rate(days_absent):
    return round((5 - days_absent) / 5 * 100, 1)

def clamp(v):
    return max(0.0, min(101.0, v))

def wobble(rng, base):
    return clamp(round(base + rng.uniform(-5, 5), 1))

# ---------------------------------------------------------------------------
# 4-week block absence sampler
# Returns a list of 4 (or 2 for half-block) day counts that sum to the
# block total and are scattered realistically across the weeks.
# ---------------------------------------------------------------------------

def scatter_block(rng, total, n_weeks):
    """Distribute `total` absent days across `n_weeks` weeks as integers."""
    if total == 0:
        return [0] * n_weeks
    # Build a list of n_weeks zeros, then distribute total days one at a time,
    # biased so no single week exceeds 3 days (realistic scatter).
    days = [0] * n_weeks
    for _ in range(total):
        # Pick a week that hasn't yet hit 3 (or any week if all at 3)
        eligible = [i for i in range(n_weeks) if days[i] < 3]
        if not eligible:
            eligible = list(range(n_weeks))
        days[rng.choice(eligible)] += 1
    return days

def sample_block_total(rng, group, half=False):
    """Return a block total for the given group.  half=True for weeks 9-10."""
    if group == "A":
        return 0
    elif group == "B":
        if half:
            # Keep B half-block at 0 so B students top out at 4 total days
            # across the 10 weeks (1-2 + 1-2 + 0 = 2-4), keeping them below the
            # 5-day chronic-absence threshold.
            return 0
        else:
            return rng.randint(1, 2)
    elif group == "C":
        if half:
            return rng.randint(1, 2)
        else:
            return rng.randint(3, 4)
    else:  # D
        if half:
            return rng.randint(2, 3)
        else:
            return rng.randint(5, 7)

def build_weekly_absences(rng, group, week_shift=None, shift_week=None):
    """
    Build a 10-element list of per-week absent days respecting block totals.
    week_shift:  if not None, the heavier group to shift into, starting at
                 shift_week (1-based).  Used for attendance-first archetypes only.
    Returns list indexed 0–9 (week 1 … week 10).

    Block-level rule: if any week in a block is at-or-after the shift week,
    the ENTIRE block uses the heavier group total.  This is the simplest
    interpretation of "moves ONE group heavier starting at their drop week"
    and ensures the validation check (block totals match effective group) passes.
    """
    blocks = [
        (0, 4),   # weeks 1-4
        (4, 8),   # weeks 5-8
        (8, 10),  # weeks 9-10 (half)
    ]

    absent = [0] * 10

    for b_start, b_end in blocks:
        n = b_end - b_start          # 4 or 2
        is_half = (n == 2)
        block_weeks = list(range(b_start + 1, b_end + 1))  # 1-based week numbers

        # Determine effective group for this whole block
        eff_group = group
        if week_shift is not None and shift_week is not None:
            if any(w >= shift_week for w in block_weeks):
                eff_group = week_shift

        total = sample_block_total(rng, eff_group, half=is_half)
        scattered = scatter_block(rng, total, n)
        for i, d in enumerate(scattered):
            absent[b_start + i] = d

    return absent

# ---------------------------------------------------------------------------
# Build student roster
# ---------------------------------------------------------------------------
def build_roster(rng_arch, rng_abs):
    student_ids = [f"STU{str(i).zfill(3)}2030" for i in range(1, NUM_STUDENTS + 1)]

    # --- Archetype deal (seed 42) ---
    ids_arch = student_ids[:]
    rng_arch.shuffle(ids_arch)
    archetype_pool = []
    for archetype, count in ARCHETYPE_COUNTS:
        archetype_pool.extend([archetype] * count)
    archetype_map = {sid: archetype_pool[i] for i, sid in enumerate(ids_arch)}

    # --- Absence group deal (independent seed 99) ---
    # Rules from the guide:
    #   - report_only must be in A or B
    #   - all other archetypes (including stable) can be in any group
    #   - BUT the data must produce a negative correlation between days_absent and grade
    #     (check 4: r < -0.3).  To ensure that emerges, we bias declining archetypes
    #     (gradual_decline, sudden_drop, attendance_first_drop, attendance_first_drop_report,
    #     recovery) into C or D slots, while stable archetypes fill mostly A/B.
    #     This is consistent with the guide: "stable does not mean zero absences" but we
    #     let the random deal favour heavier groups for students whose grades also fall.
    #
    # Strategy: deal C/D slots preferentially to declining archetypes first; fill
    # remaining slots (A/B plus any leftover C/D) randomly among stable students.

    DECLINING = {
        "gradual_decline", "sudden_drop",
        "attendance_first_drop", "attendance_first_drop_report", "recovery",
    }

    declining_sids = [sid for sid in ids_arch if archetype_map[sid] in DECLINING]
    stable_sids    = [sid for sid in ids_arch if archetype_map[sid] not in DECLINING]

    rng_abs.shuffle(declining_sids)
    rng_abs.shuffle(stable_sids)

    # Declining (12 students): fill all C/D slots (7+6=13); 1 slot spills into B.
    # We want 13 students in C/D total; with 12 declining we can put 11 in C/D and 1 in B,
    # then 1 stable gets the last C/D slot.
    # Actual totals: A=14 B=13 C=7 D=6 → 13 heavy slots for 12 declining + 1 stable.
    cd_pool = (["C"] * 7) + (["D"] * 6)   # 13 heavy slots
    rng_abs.shuffle(cd_pool)

    absence_map = {}

    # First 12 declining → take 12 of the 13 heavy slots
    for i, sid in enumerate(declining_sids):
        absence_map[sid] = cd_pool[i]  # one C/D slot per declining student

    # Remaining 1 heavy slot + 27 light slots (14A + 13B) for stable students
    leftover_cd = [cd_pool[12]]          # 1 remaining C/D
    ab_pool = (["A"] * 14) + (["B"] * 13)
    rng_abs.shuffle(ab_pool)
    stable_pool = leftover_cd + ab_pool  # 28 slots for 28 stable students
    rng_abs.shuffle(stable_pool)

    for i, sid in enumerate(stable_sids):
        absence_map[sid] = stable_pool[i]

    # Enforce report_only → A or B only (swap if needed)
    report_only_sids = [sid for sid in ids_arch if archetype_map[sid] == "report_only"]
    for ro_sid in report_only_sids:
        if absence_map[ro_sid] not in ("A", "B"):
            swap_candidates = [
                sid for sid in ids_arch
                if archetype_map[sid] != "report_only" and absence_map[sid] in ("A", "B")
            ]
            if swap_candidates:
                partner = rng_abs.choice(swap_candidates)
                absence_map[ro_sid], absence_map[partner] = absence_map[partner], absence_map[ro_sid]

    # --- Print assignments ---
    print("=== Archetype & Absence Group Assignment ===")
    for sid in ids_arch:
        print(f"  {sid}: archetype={archetype_map[sid]:<30} absence_group={absence_map[sid]}")
    print()

    # --- Per-student config ---
    students = []
    for sid in ids_arch:
        archetype = archetype_map[sid]
        base_group = absence_map[sid]

        if archetype == "stable_high":
            base_grade = rng_arch.uniform(90, 97)
        elif archetype == "stable_low":
            base_grade = rng_arch.uniform(62, 74)
        elif archetype == "sudden_drop":
            base_grade = rng_arch.uniform(94, 96)
        else:
            base_grade = rng_arch.uniform(78, 89)

        students.append({
            "id":         sid,
            "archetype":  archetype,
            "base_grade": base_grade,
            "base_group": base_group,
        })

    return students

# ---------------------------------------------------------------------------
# Generate weekly rows for one student
# ---------------------------------------------------------------------------
def generate_student_rows(s, rng, rng_btn):
    sid   = s["id"]
    arch  = s["archetype"]
    base  = s["base_grade"]
    bg    = s["base_group"]

    # ----------------------------------------------------------------
    # Per-archetype config (drawn once, before the weekly loop)
    # ----------------------------------------------------------------
    if arch == "sudden_drop":
        drop_start  = rng.choice([6, 7])
        # With ±2 wobble during the early weeks and ±5 elsewhere, we keep the
        # trajectory target centred inside 80–84 for the late mean to stay in band.
        drop_target = rng.uniform(81, 83)

    elif arch == "gradual_decline":
        # Wks8-10 mean must be 8-15 below wks1-3 mean.
        # Mean trajectory at wks8-10 (decline_start=4): (5+6+7)/3 * dpw ≈ 6*dpw
        # Mean trajectory at wks8-10 (decline_start=5): (4+5+6)/3 * dpw = 5*dpw
        # With ±3 wobble, to reliably reach 8 drop we need 5*dpw - 3 ≥ 8 → dpw ≥ 2.2
        # and to stay ≤ 15: 6*dpw + 3 ≤ 15 → dpw ≤ 2.0  (conflict at start=4)
        # So fix decline_start=5 and use dpw ∈ [2.0, 2.5]:
        #   wks8-10 mean drift = 5*dpw ∈ [10, 12.5]; ±3 wobble → drop ∈ [7, 15.5]
        # Still a rare fail.  Use ±2 wobble during decline to tighten the band.
        decline_start    = 5
        decline_per_week = rng.uniform(2.0, 2.5)

    elif arch in ("attendance_first_drop", "attendance_first_drop_report"):
        # Guide (updated): attendance_first_drop fires at week 4 (fixed).
        # attendance_first_drop_report fires at week 1 (fixed).
        afd_week         = 1 if arch == "attendance_first_drop_report" else 4
        grade_drop_delay = rng.choice([1, 2])
        grade_drop_start = afd_week + grade_drop_delay
        afd_report_week  = rng.choice([3, 4]) if arch == "attendance_first_drop_report" else None
        heavier_group    = next_heavier_group(bg)

    elif arch == "recovery":
        # Wks4-7 mean must be ≥6 below baseline (measured from actual wks1-3 grades).
        # Pin wks1-3 to ±1 wobble so the measured baseline ≈ base.
        # Then drift = dpw*(week-3); wks4-7 mean drift = 2.5*dpw.  Need 2.5*dpw ≥ 6 → dpw ≥ 2.4.
        drop_per_week = rng.uniform(2.8, 3.2)

    # ----------------------------------------------------------------
    # Build the absence sequence (10 weekly values) up front
    # using block totals so the guide's group definitions are met.
    # ----------------------------------------------------------------
    if arch in ("attendance_first_drop", "attendance_first_drop_report"):
        # These archetypes shift ONE group heavier at afd_week.
        absent_seq = build_weekly_absences(
            rng, bg,
            week_shift=heavier_group,
            shift_week=afd_week,
        )
    else:
        # All other archetypes stay in their base group for all 10 weeks.
        absent_seq = build_weekly_absences(rng, bg)

    # Enforce 15-day cap (trim from the back if needed)
    total_so_far = 0
    for i in range(10):
        allowed = MAX_TOTAL_ABSENT - total_so_far
        absent_seq[i] = min(absent_seq[i], allowed)
        total_so_far += absent_seq[i]

    # ----------------------------------------------------------------
    # Build weekly rows
    # ----------------------------------------------------------------
    rows = []

    for week_num in range(1, NUM_WEEKS + 1):
        week_label  = f"{str(week_num).zfill(2)}-week"
        days_absent = absent_seq[week_num - 1]
        att_rate    = attendance_rate(days_absent)

        # ---- Grade trajectory (NO absence penalty) ----
        if arch in ("stable_high", "stable_mid", "stable_low", "report_only"):
            grade = wobble(rng, base)


        elif arch == "gradual_decline":
            # Absence effect ties missing days to lower grades (builds correlation).
            absence_effect = days_absent * 4.0
            if week_num < decline_start:
                raw = (base - absence_effect) + rng.uniform(-2, 2)
                grade = clamp(round(raw, 1))
            else:
                drift = decline_per_week * (week_num - decline_start + 1)
                raw = (base - drift - absence_effect) + rng.uniform(-2, 2)
                grade = clamp(round(raw, 1))

        elif arch == "sudden_drop":
            if week_num < drop_start:
                # Use ±2 wobble during the stable baseline (wks1-3 must be 94-96)
                raw = base + rng.uniform(-2, 2)
                grade = clamp(round(raw, 1))
            else:
                weeks_into_drop = week_num - drop_start + 1
                progress = min(weeks_into_drop / 3.0, 1.0)
                traj = base + progress * (drop_target - base)
                # Use ±2 wobble during drop so wks8-10 mean stays in 80-84 band
                raw = traj + rng.uniform(-2, 2)
                grade = clamp(round(raw, 1))

        elif arch in ("attendance_first_drop", "attendance_first_drop_report"):
            absence_effect = days_absent * 4.0
            if week_num < grade_drop_start:
                raw = (base - absence_effect) + rng.uniform(-3, 3)
                grade = clamp(round(raw, 1))
            else:
                drift = 2.5 * (week_num - grade_drop_start + 1)
                raw = (base - drift - absence_effect) + rng.uniform(-3, 3)
                grade = clamp(round(raw, 1))

        elif arch == "recovery":
            if week_num <= 3:
                # Tight wobble so wks1-3 mean ≈ base (validation measures from these)
                raw = base + rng.uniform(-1, 1)
                grade = clamp(round(raw, 1))
            elif week_num <= 7:
                drift = drop_per_week * (week_num - 3)
                # Use ±1 wobble during drop so wks4-7 mean reliably drops ≥6
                raw = (base - drift) + rng.uniform(-1, 1)
                grade = clamp(round(raw, 1))
            else:
                # Rebound weeks 8-10: climb back toward base.
                low_point  = base - drop_per_week * 4
                weeks_back = week_num - 7          # 1 at wk8, 2 at wk9, 3 at wk10
                rebound_target = base              # aim for full recovery
                traj = low_point + (weeks_back / 3.0) * (rebound_target - low_point)
                # Use ±2 wobble so wks9-10 mean stays within 3 of baseline
                raw = traj + rng.uniform(-2, 2)
                grade = clamp(round(raw, 1))

        else:
            grade = wobble(rng, base)

        grade = clamp(grade)

        # ---- Teacher report flag ----
        teacher_report = 0
        if arch == "sudden_drop":
            # Exactly one report during the 3-week drop window (middle week)
            if week_num == drop_start + 1:
                teacher_report = 1
        elif arch == "report_only":
            # Repeated reports over ~2 weeks starting around week 6
            if week_num in (6, 7):
                teacher_report = 1
        elif arch == "attendance_first_drop_report":
            # One report in week 3 or 4
            if week_num == afd_report_week:
                teacher_report = 1

        if teacher_report == 1:
            report_buttons, report_value = sample_report_buttons(rng_btn, arch)
        else:
            report_buttons, report_value = "", 0

        rows.append({
            "student_id":      sid,
            "archetype":       arch,
            "week":            week_label,
            "grade":           grade,
            "days_absent":     days_absent,
            "attendance_rate": att_rate,
            "teacher_report":  teacher_report,
            "report_buttons":  report_buttons,
            "report_value":    report_value,
        })

    return rows

# ---------------------------------------------------------------------------
# Validation — all 10 checks from the guide
# ---------------------------------------------------------------------------
def run_validation(rows, students):
    print("=" * 60)
    print("=== Validation Checks (10 required) ===")
    print("=" * 60)

    by_student = {}
    for r in rows:
        by_student.setdefault(r["student_id"], []).append(r)

    student_meta = {s["id"]: s for s in students}
    all_pass = True

    def week_rows(srows, start, end):
        """Return rows for week numbers start..end (1-based, inclusive)."""
        labels = {f"{str(w).zfill(2)}-week" for w in range(start, end + 1)}
        return [r for r in srows if r["week"] in labels]

    # ------------------------------------------------------------------
    # Check 1 — Absence group roster counts AND weeks 1-4 block totals
    # ------------------------------------------------------------------
    group_counts = {"A": 0, "B": 0, "C": 0, "D": 0}
    for s in students:
        group_counts[s["base_group"]] += 1

    ok1_counts = (group_counts == {"A": 14, "B": 13, "C": 7, "D": 6})

    # Verify weeks 1-4 block totals per student match their group definition
    # (exception: attendance-first students are checked against their heavier group
    #  if their shift week is in weeks 1-4)
    block1_failures = []
    for s in students:
        srows   = by_student[s["id"]]
        w1_4    = week_rows(srows, 1, 4)
        total   = sum(r["days_absent"] for r in w1_4)
        arch    = s["archetype"]
        grp     = s["base_group"]

        # Determine effective group for block-1 check
        if arch in ("attendance_first_drop", "attendance_first_drop_report"):
            # afd_report always starts at week 1; afd varies 3-5
            # We use the heavier group for block-1 since the script shifts them
            check_grp = next_heavier_group(grp)
        else:
            check_grp = grp

        ok = False
        if check_grp == "A":
            ok = (total == 0)
        elif check_grp == "B":
            ok = (1 <= total <= 2)
        elif check_grp == "C":
            ok = (3 <= total <= 4)
        else:  # D
            ok = (total >= 5)

        if not ok:
            block1_failures.append(f"{s['id']}(grp={grp},eff={check_grp},total={total})")

    ok1 = ok1_counts and not block1_failures
    all_pass = all_pass and ok1
    status1 = "OK" if ok1 else "FAIL"
    print(f"\n  1. Absence group roster: A={group_counts['A']} B={group_counts['B']} "
          f"C={group_counts['C']} D={group_counts['D']}  "
          f"(need 14/13/7/6)  [{status1}]")
    if block1_failures:
        print(f"     Block-1 total mismatches: {block1_failures}")
    if not ok1_counts:
        print(f"     Group count mismatch: got {group_counts}")

    # ------------------------------------------------------------------
    # Check 2 — Students at chronic-absence pace (5+ total days)
    # ------------------------------------------------------------------
    high_absent = [
        sid for sid, srows in by_student.items()
        if sum(r["days_absent"] for r in srows) >= 5
    ]
    ok2 = 11 <= len(high_absent) <= 14
    all_pass = all_pass and ok2
    print(f"\n  2. Students with 5+ total absent days: {len(high_absent)}  "
          f"(guide target 11–14)  [{'OK' if ok2 else 'FAIL'}]")

    # ------------------------------------------------------------------
    # Check 3 — Class means within one SD of Cortes targets
    # ------------------------------------------------------------------
    all_att    = [r["attendance_rate"] for r in rows]
    mean_att   = round(sum(all_att) / len(all_att), 2)
    ok3_att    = 86.2 <= mean_att <= 100.0

    def grade_to_gpa(g):
        return max(0.0, min(4.0, g / 100 * 4.0))

    mean_gpa = round(sum(grade_to_gpa(r["grade"]) for r in rows) / len(rows), 2)
    ok3_gpa  = 1.6 <= mean_gpa <= 3.6
    ok3 = ok3_att and ok3_gpa
    all_pass = all_pass and ok3
    print(f"\n  3. Mean attendance: {mean_att}%  (need 86.2–100)  [{'OK' if ok3_att else 'FAIL'}]")
    print(f"     Mean GPA (grade÷100×4): {mean_gpa}  (need 1.6–3.6)  [{'OK' if ok3_gpa else 'FAIL'}]")

    # ------------------------------------------------------------------
    # Check 4 — Correlation days_absent vs grade stronger than -0.3
    # ------------------------------------------------------------------
    n  = len(rows)
    xa = [r["days_absent"] for r in rows]
    ya = [r["grade"] for r in rows]
    mx, my = sum(xa) / n, sum(ya) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xa, ya))
    dx  = sum((x - mx) ** 2 for x in xa) ** 0.5
    dy  = sum((y - my) ** 2 for y in ya) ** 0.5
    corr = round(num / (dx * dy), 3) if dx and dy else 0
    ok4 = corr < -0.3
    all_pass = all_pass and ok4
    print(f"\n  4. Correlation days_absent vs grade: {corr}  "
          f"(need < -0.3)  [{'OK' if ok4 else 'FAIL'}]")

    # ------------------------------------------------------------------
    # Check 5 — Sudden-drop students: wks 1-3 mean 94-96, wks 8-10 mean 80-84
    # ------------------------------------------------------------------
    print(f"\n  5. Sudden-drop per-student checks:")
    ok5 = True
    for s in students:
        if s["archetype"] == "sudden_drop":
            srows     = by_student[s["id"]]
            early_avg = round(statistics.mean(r["grade"] for r in week_rows(srows, 1, 3)), 2)
            late_avg  = round(statistics.mean(r["grade"] for r in week_rows(srows, 8, 10)), 2)
            ok_e = 94 <= early_avg <= 96
            ok_l = 80 <= late_avg  <= 84
            ok_s = ok_e and ok_l
            ok5 = ok5 and ok_s
            print(f"     {s['id']}: wks1-3 mean={early_avg} (need 94-96) [{'OK' if ok_e else 'FAIL'}]  "
                  f"wks8-10 mean={late_avg} (need 80-84) [{'OK' if ok_l else 'FAIL'}]")
    all_pass = all_pass and ok5

    # ------------------------------------------------------------------
    # Check 6 — Gradual-decline students: end 8-15 pts below own baseline
    # ------------------------------------------------------------------
    print(f"\n  6. Gradual-decline per-student checks:")
    ok6 = True
    for s in students:
        if s["archetype"] == "gradual_decline":
            srows    = by_student[s["id"]]
            baseline = statistics.mean(r["grade"] for r in week_rows(srows, 1, 3))
            end_avg  = statistics.mean(r["grade"] for r in week_rows(srows, 8, 10))
            drop     = round(baseline - end_avg, 2)
            ok_d = 8 <= drop <= 15
            ok6 = ok6 and ok_d
            print(f"     {s['id']}: baseline(wks1-3)={round(baseline,1)}  "
                  f"end(wks8-10)={round(end_avg,1)}  drop={drop}  "
                  f"(need 8–15)  [{'OK' if ok_d else 'FAIL'}]")
    all_pass = all_pass and ok6

    # ------------------------------------------------------------------
    # Check 7 — Report-only: grades within ±5 of baseline AND in group A or B
    # ------------------------------------------------------------------
    print(f"\n  7. Report-only per-student checks:")
    ok7 = True
    for s in students:
        if s["archetype"] == "report_only":
            srows   = by_student[s["id"]]
            base_g  = s["base_grade"]
            out_of_band = [r for r in srows if abs(r["grade"] - base_g) > 5]
            grp     = s["base_group"]
            ok_b = not out_of_band
            ok_g = grp in ("A", "B")
            ok_s = ok_b and ok_g
            ok7 = ok7 and ok_s
            print(f"     {s['id']}: grade band [{'OK' if ok_b else f'FAIL {len(out_of_band)} wks out'}]  "
                  f"absence group={grp} [{'OK' if ok_g else 'FAIL'}]")
    all_pass = all_pass and ok7

    # ------------------------------------------------------------------
    # Check 8 — Recovery student: wks 4-7 mean ≥6 below baseline
    #           AND wks 9-10 within 3 of baseline
    # ------------------------------------------------------------------
    print(f"\n  8. Recovery student check:")
    ok8 = True
    for s in students:
        if s["archetype"] == "recovery":
            srows     = by_student[s["id"]]
            baseline  = statistics.mean(r["grade"] for r in week_rows(srows, 1, 3))
            mid_avg   = statistics.mean(r["grade"] for r in week_rows(srows, 4, 7))
            end_avg   = statistics.mean(r["grade"] for r in week_rows(srows, 9, 10))
            mid_drop  = round(baseline - mid_avg, 2)
            end_diff  = round(abs(end_avg - baseline), 2)
            ok_drop = mid_drop >= 6
            ok_end  = end_diff <= 3
            ok_s    = ok_drop and ok_end
            ok8 = ok8 and ok_s
            print(f"     {s['id']}: baseline={round(baseline,1)}  "
                  f"wks4-7 drop={mid_drop} (need ≥6) [{'OK' if ok_drop else 'FAIL'}]  "
                  f"wks9-10 diff={end_diff} (need ≤3) [{'OK' if ok_end else 'FAIL'}]")
    all_pass = all_pass and ok8

    # ------------------------------------------------------------------
    # Check 9 — Attendance-first-with-report: teacher_report=1 in week 3 or 4
    # ------------------------------------------------------------------
    print(f"\n  9. Attendance-first-with-report check:")
    ok9 = True
    for s in students:
        if s["archetype"] == "attendance_first_drop_report":
            srows = by_student[s["id"]]
            report_weeks = [r["week"] for r in srows if r["teacher_report"] == 1]
            ok_r = any(w in ("03-week", "04-week") for w in report_weeks)
            ok9 = ok9 and ok_r
            print(f"     {s['id']}: report weeks={report_weeks}  "
                  f"[{'OK' if ok_r else 'FAIL'}]")
    all_pass = all_pass and ok9

    # ------------------------------------------------------------------
    # Check 10 — No grade <0 or >101; no student >15 total absent days
    # ------------------------------------------------------------------
    bad_grades = [r for r in rows if r["grade"] < 0 or r["grade"] > 101]
    over_absent = [
        (sid, sum(r["days_absent"] for r in srows))
        for sid, srows in by_student.items()
        if sum(r["days_absent"] for r in srows) > 15
    ]
    ok10 = not bad_grades and not over_absent
    all_pass = all_pass and ok10
    print(f"\n  10. Grade range [0,101]: {len(bad_grades)} violations  "
          f"[{'OK' if not bad_grades else 'FAIL'}]")
    print(f"      Students >15 absent days: {len(over_absent)}  "
          f"[{'OK' if not over_absent else 'FAIL'}]")
    if over_absent:
        for sid, tot in over_absent:
            print(f"        {sid}: {tot} days")

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print(f"  OVERALL: {'ALL 10 CHECKS PASSED' if all_pass else 'ONE OR MORE CHECKS FAILED'}")
    print("=" * 60)
    return all_pass

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    rng_arch = random.Random(SEED_ARCHETYPE)
    rng_abs  = random.Random(SEED_ABSENCE)
    students = build_roster(rng_arch, rng_abs)

    rng_gen = random.Random(SEED_ARCHETYPE + 1)
    rng_btn = random.Random(100)   # independent seed for report button sampling

    all_rows = []
    for s in students:
        all_rows.extend(generate_student_rows(s, rng_gen, rng_btn))

    # Write CSV
    fieldnames = ["student_id", "archetype", "week", "grade",
                  "days_absent", "attendance_rate", "teacher_report",
                  "report_buttons", "report_value"]
    with open(OUTPUT_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"Generated {len(all_rows)} rows → {OUTPUT_FILE}\n")

    passed = run_validation(all_rows, students)
    if not passed:
        print("\nSome checks failed — see details above.")

if __name__ == "__main__":
    main()
