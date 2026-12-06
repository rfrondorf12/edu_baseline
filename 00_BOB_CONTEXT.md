# IBM Bob Context Kit — Early Check-In Monitor

Read this entire spec before writing code. Follow every rule literally. Do NOT invent thresholds, add demographics, or use the word "risk".

## 1. Stack & Files
- **Language / UI:** Python 3 + Streamlit (`pandas` + `streamlit` only).
- **Files to create/maintain:**
  - `engine.py` — pure data loading, baseline, flagging, ranking, recovery, and explanation logic (NO Streamlit imports).
  - `test_engine.py` — automated checks against `student_data.csv`.
  - `app.py` — Streamlit dashboard importing `engine.py`.
- **Data source:** `student_data.csv` (40 students × 10 weeks = 400 rows).

## 2. CSV Schema (`student_data.csv`)
Columns:
- `student_id` (`STU0012030`..`STU0402030`) — pseudonymous only; NEVER display or invent names.
- `archetype` — demo metadata ONLY. **FORBIDDEN in `engine.py` flagging logic** (only allowed in `test_engine.py` assertions).
- `week` (`01-week` .. `10-week`) — parse week int `1..10`.
- `grade` (`float`, `0.0..101.0`)
- `days_absent` (`int`, `0..5`)
- `attendance_rate` (`float`, `(5 - days_absent) / 5 * 100`)
- `teacher_report` (`0` or `1`)
- `report_buttons` (`str`, semicolon-separated labels; empty if none)
- `report_value` (`int`, sum of clicked button points; `0` if none; if `teacher_report == 1` and `report_value` missing/0, fallback to `1`)

## 3. Core Non-Negotiable Rules
1. **Per-student baseline (NO universal cutoffs for primary flagging):**
   - `baseline_grade = mean(grade for weeks 1..4)`
   - `baseline_absent = mean(days_absent for weeks 1..4)`
2. **Cold start (Weeks 1–4):**
   - Change-detection channels are INACTIVE; status tag = `"Learning baseline"`.
   - Only **Absolute Support Floor** and **High-value teacher reports (`report_value >= 5`)** can flag during Weeks 1–4.
3. **Wording & Privacy:**
   - NEVER use the word `"risk"` anywhere in UI or labels. Use **"Check-In Priority"**.
   - Display `"Synthetic demo data"` label prominently in the UI header.
   - Human-in-the-loop only: **Checked in**, **Dismiss with note**, **Snooze**. Never auto-contact students/parents.

## 4. Flagging, Tiering & Ranking Logic (`engine.py`)
Evaluate a student at selected `current_week` (`w` in `1..10`) using rows `1..w`:

### Channel 1: Grades (`w >= 5`)
- `recent_2wk_grade = mean(grade[w-1], grade[w])`
- `grade_drop = baseline_grade - recent_2wk_grade`
- `4.0 <= grade_drop < 6.0` → **minor grade deviation**
- `grade_drop >= 6.0` → **significant grade deviation**

### Channel 2: Attendance (`w >= 5`)
- **Attendance deviation:** `days_absent > baseline_absent` for **2+ consecutive weeks** ending at `w` (`w-1` and `w`).
- **Chronic-absence escalation:** If student's mean `attendance_rate` over `1..w` `<= 90.0%` → **always Moderate or High** (never Soft).

### Channel 3: Teacher Quick Reports (any week `1..w`)
- Observable behaviors only (NEVER diagnoses/causes):
  - **Low (`1 pt`):** `Quiet / less class participation`, `Missing or late assignments`, `Distracted / off-task`
  - **Mid (`2 pts`):** `Visibly fatigued / head down`, `Sudden drop in class engagement`
  - **High (`5 pts`, auto-High):** `Withdrawn from peers`, `Verbalized overwhelm / distress`, `Sudden behavioral shift`, `Requested help / expressed concern`, `Expressed suicidal ideation`, `Visible evidence of self-harm`
- Sum clicked button values across all unresolved reports up to week `w` (weeks `1..w` + any live session reports added for `w`) → `active_report_value`. Reports stay active until resolved via admin action (`Checked in` / `Dismiss`).
- `active_report_value >= 5` (or any High button) → **auto-High**.

### Absolute Support Floor (Secondary, any week `1..w`)
- Triggers if student's mean `grade` (`1..w`) `< 70.0` **OR** mean `attendance_rate` (`1..w`) `< 90.0%`.
- Lands in **Moderate** (or **Soft** if only mild floor without chronic absence) with distinct **`"Support Floor"`** tag.

### Priority Tiers
- **High:**
  - `active_report_value >= 5` (auto-High), OR
  - `2` data channels deviating (grade + attendance, even with no report), OR
  - `1+` data channel deviating + active teacher report (`teacher_report == 1` / `active_report_value >= 1`).
- **Moderate:**
  - Significant grade deviation (`grade_drop >= 6.0`) OR attendance deviation alone, OR
  - `active_report_value` in `3..4` (mid level), OR
  - Chronic absence (`<= 90.0%`) or `"Support Floor"`.
- **Soft:**
  - Minor grade deviation (`4.0 <= grade_drop < 6.0`, no chronic absence, no report), OR
  - Active teacher report (`teacher_report == 1`) with `active_report_value` in `0..2` (lowest level) alone.

### Ranking Formula
Sort flagged students by:
1. Tier descending (`High` > `Moderate` > `Soft`)
2. `priority_score` descending:
   ```python
   priority_score = (
       max(0.0, baseline_grade - recent_2wk_grade)
       + max(0.0, recent_2wk_absent_avg - baseline_absent) * 5.0
       + active_report_value * 2.0
   )
   ```
   *(Where `recent_2wk_absent_avg = mean(days_absent[w-1], days_absent[w])`.)*

### Recovery / De-escalation (`w >= 6`)
- If a student was flagged in an earlier week (`5..w-1`) AND at week `w` has:
  - `abs(recent_2wk_grade - baseline_grade) <= 5.0`, AND
  - no active attendance deviation, AND
  - no teacher report in `w-1..w`, AND
  - not triggered by Support Floor:
  → Clear active flag back to **Normal / Baseline** (`status = "Recovered"`), and return full `flag_history` (list of prior flagged weeks & reasons) for the detail view.

### Plain-Language Explanations
Every flagged student must include `reasons: list[str]` citing exact numbers and weeks (e.g., `"Grades down 11.2 pts vs. Weeks 1–4 baseline (94.5 → 83.3)"`, `"Absences above own baseline for 2 consecutive weeks"`, `"Teacher report (Week 06): Visibly fatigued / head down (2 pts)"`, `"Support Floor: mean grade 67.4 < 70"`).

## 5. Streamlit UI Layout (`app.py`) — Follow `01_ux_and_design_guide.md`
Build a multi-view **Python + Streamlit** app (`st.session_state.page` routing) matching all 9 wireframe pages in `01_ux_and_design_guide.md`:
1. **Persistent Demo Controls & Branding (top/sidebar):**
   - **Brand:** `EduBaseline` — Taglines: *"Data that starts a conversation"* / *"Built to measure students against themselves, not the crowd"*.
   - **Logo:** `LOGO_SVGs/ EduBaselineLogoArtboard 1.svg` (main logo) and `LOGO_SVGs/ EduBaselineLogoArtboard 2.svg` (mark).
   - **Palette & Motion (matching `video-references/site-main-page.mov`):** Deep Navy `#0E234E`, Sky Blue `#78B9F7`, Soft Peach `#FBE4D2`, Crisp White `#FFFFFF`; sky-to-peach gradients, monospace (`Space Mono`) + bold sans (`DM Sans`) typography, floating pill nav bar, peach semi-circle stat arch, and CSS fade-in/stagger/hover animations. Functional tier pills: Coral `#ED6A5A` (High), Honey `#F4B860` (Moderate), Soft Peach `#FBE4D2` (Soft), Teal `#87BBA2` (Normal / Recovered).
   - Prominent **`Synthetic demo data`** badge/banner on every view.
   - **Week Scrubber (`01-week` .. `10-week`)** defaulting to `10-week` so the demo can step through cold start, early attendance shifts, sudden drops, and recovery.
   - **Strict Role-Scoped Navigation (`st.session_state.role`):**
     - Pressing **`I am an administrator →`** on `Main` sets role to `admin` (via `Admin Login`) and **only** gives access to Administrator screens (`Admin Home`, `Admin Flags`, `Student Profile`, `Teacher Note Detail`).
     - Pressing **`I am a teacher →`** on `Main` sets role to `teacher` (via `Teacher Login`) and **only** gives access to Teacher screens (`Teacher Dashboard`, `Teacher Report Form`).
     - Sidebar/navigation must **only** show pages allowed for the active role, plus a **`Log Out / Back to Main`** control to switch roles cleanly during the demo.
2. **9 Wireframe Views (exact components in `01_ux_and_design_guide.md`):**
   - `Main`: Welcome hero + `I am an administrator →` & `I am a teacher →` buttons + `What is this` + `By the numbers` + `FAQs`.
   - `Admin Login` / `Teacher Login`: Demo login cards (`Email or ID`, `Password`, `Log In →`, role switch link). Inputs accept text, **but clicking `Log In →` must proceed even if username/password are left blank** (zero validation blocker for demo).
   - `Admin Home`: Search by `student_id`, menu drawer (`FLAGS`, `RESOURCES`, `ABOUT`, `MESSAGES`), `% of students ID'd as struggling` banner + `view flags →`, `FAQS` card, `messages` card.
   - `Admin Flags`: Filter sidebar (`High / Moderate / Soft / Support Floor`, `teacher note`, `resolved`) + ranked table (`Student #`, `Flag type` + plain-language reason, `teacher note?`, `view →` button).
   - `Student Profile`: `student_id` + `Status:` badge (NO real names), dual-line `Performance` chart (`Days Absent` & `Grade/GPA` vs. **own Weeks 1–4 baseline**, checkboxes for `GPA` / `Attendance` / `Teacher notes`, clickable note markers), `History` table (`Flag type`, `Week`, `resolved?`), and HITL `Notes / Actions` (**Checked in**, **Dismiss with note**, **Snooze**, `+ Add Note` stored in `st.session_state`).
   - `Teacher Note Detail`: `teacher info`, `DATE/Week`, `Reported student` + `view` back button, `Button issues:` pill tags + point sum, and `written notes:`.
   - `Teacher Dashboard`: `"Hi There!"` banner + `submit a form` CTA, `FAQS` card, `messages` card.
   - `Teacher Report Form`: `Student #` dropdown (autofills ID; optional photo toggle hidden by default), `This student:` observable-behavior buttons (Low `1 pt`, Mid `2 pt`, High `5 pt` from §4), live point sum, `other notes:`, `Submit` → appends report to `st.session_state` for `current_week` and re-ranks immediately.
