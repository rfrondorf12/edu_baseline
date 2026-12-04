"""
engine.py — EduBaseline Early Check-In Engine
No Streamlit imports. No 'risk' wording. No archetype column in flagging logic.
"""

import pandas as pd
from typing import Optional

DATA_PATH = "student_data.csv"

TIER_ORDER = {"High": 3, "Moderate": 2, "Soft": 1}

LOW_BUTTONS = ["Quiet / less class participation", "Missing or late assignments", "Distracted / off-task"]
MID_BUTTONS = ["Visibly fatigued / head down", "Sudden drop in class engagement"]
HIGH_BUTTONS = [
    "Withdrawn from peers",
    "Verbalized overwhelm / distress",
    "Sudden behavioral shift",
    "Requested help / expressed concern",
    "Expressed suicidal ideation",
    "Visible evidence of self-harm",
]
BUTTON_POINTS = {b: 1 for b in LOW_BUTTONS}
BUTTON_POINTS.update({b: 2 for b in MID_BUTTONS})
BUTTON_POINTS.update({b: 5 for b in HIGH_BUTTONS})


def load_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["week_int"] = df["week"].str.extract(r"(\d+)").astype(int)
    df["report_value"] = pd.to_numeric(df["report_value"], errors="coerce").fillna(0).astype(int)
    df["report_buttons"] = df["report_buttons"].fillna("").astype(str)
    # Fallback: teacher_report==1 but report_value==0 → treat as 1 pt
    mask = (df["teacher_report"] == 1) & (df["report_value"] == 0)
    df.loc[mask, "report_value"] = 1
    return df


def _baseline(student_rows: pd.DataFrame):
    """Return (baseline_grade, baseline_absent) from weeks 1–4."""
    bl = student_rows[student_rows["week_int"] <= 4]
    if bl.empty:
        return None, None
    return bl["grade"].mean(), bl["days_absent"].mean()


def _active_report_value(student_rows: pd.DataFrame, w: int, extra_reports: Optional[list] = None) -> tuple:
    """Sum report_value for all unresolved reports up to week w. Returns (active_report_value, report_reasons)."""
    window = student_rows[student_rows["week_int"] <= w]
    total = int(window["report_value"].sum())
    reasons = []
    for _, row in window.iterrows():
        if row["teacher_report"] == 1:
            btns = row["report_buttons"]
            pts = row["report_value"]
            wk = f"{row['week_int']:02d}"
            label = f" ({btns})" if btns else ""
            reasons.append(f"Teacher report (Week {wk}){label} ({pts} pts)")
    # live session extra reports
    if extra_reports:
        for rep in extra_reports:
            total += rep.get("report_value", 0)
            if rep.get("report_value", 0) >= 1:
                btns = rep.get("report_buttons", "")
                pts = rep.get("report_value", 0)
                label = f" ({btns})" if btns else ""
                reasons.append(f"Teacher report (Week {w:02d}, live){label} ({pts} pts)")
    return total, reasons


def _evaluate_student(student_rows: pd.DataFrame, w: int, extra_reports: Optional[list] = None) -> dict:
    """Evaluate one student at week w. Returns a result dict."""
    sid = student_rows["student_id"].iloc[0]
    rows_up_to_w = student_rows[student_rows["week_int"] <= w]

    baseline_grade, baseline_absent = _baseline(student_rows)

    # Cold start
    if w <= 4 or baseline_grade is None:
        active_rv, rep_reasons = _active_report_value(rows_up_to_w, w, extra_reports)
        if active_rv >= 5:
            # High-value teacher report during cold start
            return {
                "student_id": sid,
                "tier": "High",
                "status": "Flagged",
                "priority_score": float(active_rv * 2.0),
                "reasons": rep_reasons or ["High-value teacher report during baseline period"],
                "baseline_grade": baseline_grade,
                "baseline_absent": baseline_absent,
                "flag_history": [],
                "recovered": False,
            }
        # Support floor check (absolute — any week)
        mean_grade_all = rows_up_to_w["grade"].mean()
        mean_att_all = rows_up_to_w["attendance_rate"].mean()
        if mean_grade_all < 70.0 or mean_att_all < 90.0:
            floor_reasons = []
            if mean_grade_all < 70.0:
                floor_reasons.append(f"Support Floor: mean grade {mean_grade_all:.1f} < 70")
            if mean_att_all < 90.0:
                floor_reasons.append(f"Support Floor: mean attendance {mean_att_all:.1f}% < 90%")
            return {
                "student_id": sid,
                "tier": "Moderate",
                "status": "Flagged",
                "priority_score": 0.0,
                "reasons": floor_reasons,
                "baseline_grade": baseline_grade,
                "baseline_absent": baseline_absent,
                "flag_history": [],
                "recovered": False,
                "support_floor": True,
            }
        return {
            "student_id": sid,
            "tier": None,
            "status": "Learning baseline",
            "priority_score": 0.0,
            "reasons": [],
            "baseline_grade": baseline_grade,
            "baseline_absent": baseline_absent,
            "flag_history": [],
            "recovered": False,
        }

    # --- w >= 5 ---
    row_w = rows_up_to_w[rows_up_to_w["week_int"] == w]
    row_wm1 = rows_up_to_w[rows_up_to_w["week_int"] == w - 1]

    grade_w = float(row_w["grade"].iloc[0]) if not row_w.empty else baseline_grade
    grade_wm1 = float(row_wm1["grade"].iloc[0]) if not row_wm1.empty else baseline_grade
    absent_w = int(row_w["days_absent"].iloc[0]) if not row_w.empty else 0
    absent_wm1 = int(row_wm1["days_absent"].iloc[0]) if not row_wm1.empty else 0

    recent_2wk_grade = (grade_wm1 + grade_w) / 2.0
    grade_drop = baseline_grade - recent_2wk_grade
    recent_2wk_absent_avg = (absent_wm1 + absent_w) / 2.0

    # Channel 1: Grades
    grade_minor = 4.0 <= grade_drop < 6.0
    grade_significant = grade_drop >= 6.0

    # Channel 2: Attendance deviation = absent > baseline for 2 consec weeks ending at w
    att_dev = (absent_wm1 > baseline_absent) and (absent_w > baseline_absent)
    # Chronic absence
    mean_att_all = rows_up_to_w["attendance_rate"].mean()
    chronic_absence = mean_att_all <= 90.0

    # Channel 3: Teacher reports
    active_rv, rep_reasons = _active_report_value(rows_up_to_w, w, extra_reports)
    has_report = active_rv >= 1

    # Support floor
    mean_grade_all = rows_up_to_w["grade"].mean()
    support_floor = mean_grade_all < 70.0 or mean_att_all < 90.0
    floor_reasons = []
    if mean_grade_all < 70.0:
        floor_reasons.append(f"Support Floor: mean grade {mean_grade_all:.1f} < 70")
    if mean_att_all < 90.0 and not (att_dev or chronic_absence):
        floor_reasons.append(f"Support Floor: mean attendance {mean_att_all:.1f}% < 90%")

    # Build reasons
    reasons = []
    if grade_significant:
        reasons.append(
            f"Grades down {grade_drop:.1f} pts vs. Weeks 1–4 baseline ({baseline_grade:.1f} → {recent_2wk_grade:.1f})"
        )
    elif grade_minor:
        reasons.append(
            f"Minor grade dip {grade_drop:.1f} pts vs. Weeks 1–4 baseline ({baseline_grade:.1f} → {recent_2wk_grade:.1f})"
        )
    if att_dev:
        reasons.append(f"Absences above own baseline for 2 consecutive weeks")
    if chronic_absence:
        reasons.append(f"Chronic absence: mean attendance {mean_att_all:.1f}% ≤ 90%")
    reasons.extend(rep_reasons)
    reasons.extend(floor_reasons)

    # Determine tier
    tier = None
    grade_channel = grade_minor or grade_significant
    att_channel = att_dev

    if active_rv >= 5:
        tier = "High"
    elif (grade_channel and att_channel):
        tier = "High"
    elif (grade_channel or att_channel) and has_report:
        tier = "High"
    elif grade_significant or att_channel or chronic_absence or (active_rv in range(3, 5)) or support_floor:
        tier = "Moderate"
    elif grade_minor or (has_report and active_rv <= 2):
        tier = "Soft"

    if chronic_absence and tier == "Soft":
        tier = "Moderate"

    priority_score = (
        max(0.0, grade_drop)
        + max(0.0, recent_2wk_absent_avg - baseline_absent) * 5.0
        + active_rv * 2.0
    )

    return {
        "student_id": sid,
        "tier": tier,
        "status": "Flagged" if tier else "Normal",
        "priority_score": priority_score,
        "reasons": reasons,
        "baseline_grade": baseline_grade,
        "baseline_absent": baseline_absent,
        "recent_2wk_grade": recent_2wk_grade,
        "grade_drop": grade_drop,
        "active_report_value": active_rv,
        "flag_history": [],
        "recovered": False,
        "support_floor": support_floor,
    }


def evaluate_cohort(df: pd.DataFrame, current_week: str, extra_reports: Optional[list] = None):
    """
    Evaluate all students at current_week.
    Returns: (flagged_ranked, recovered, details)
      flagged_ranked — list of result dicts sorted by tier then priority_score
      recovered      — list of result dicts for students who recovered this week
      details        — dict keyed by student_id of full result
    """
    w = int(current_week.split("-")[0])
    student_ids = df["student_id"].unique()

    # Build per-student flag history from weeks 5..w-1
    flag_history_map: dict = {sid: [] for sid in student_ids}
    if w >= 6:
        for past_w in range(5, w):
            for sid in student_ids:
                srows = df[df["student_id"] == sid]
                res = _evaluate_student(srows, past_w, None)
                if res["tier"]:
                    flag_history_map[sid].append({
                        "week": f"{past_w:02d}-week",
                        "tier": res["tier"],
                        "reasons": res["reasons"],
                        "resolved": False,
                    })

    flagged = []
    recovered = []
    details = {}

    for sid in student_ids:
        srows = df[df["student_id"] == sid]
        er = [r for r in (extra_reports or []) if r.get("student_id") == sid]
        res = _evaluate_student(srows, w, er if er else None)
        res["flag_history"] = flag_history_map[sid]

        # Recovery check (w >= 6)
        if w >= 6 and flag_history_map[sid]:
            # Was flagged before; check if recovered now
            if res["tier"] is None:
                res["recovered"] = True
                res["status"] = "Recovered"
                recovered.append(res)
            else:
                flagged.append(res)
        elif res["tier"]:
            flagged.append(res)

        details[sid] = res

    # Sort flagged: tier desc, priority_score desc
    flagged_ranked = sorted(
        flagged,
        key=lambda r: (TIER_ORDER.get(r["tier"], 0), r["priority_score"]),
        reverse=True,
    )

    return flagged_ranked, recovered, details
