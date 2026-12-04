**How to use:** generate a script to be able to run in the terminal. The script should outline all of the rules included in this guide. The script needs to follow these rules so that generated data reflects realistic data. Do not include text in italics in the data.

The script should be seeded, so that every run is the same shuffle. Use Python's random module with random.seed(42).

10 weeks of data will be generated, labeled in the format: "01-week" "10-week"

Data will reflect a class of 40 students.
Mean attendance rate should be 94.2 (8.0 standard deviation)
Mean Grade Point average (GPA) should be 2.6 (1.0 standard deviation)
GPA is calculated as grade ÷ 100 × 4. These means are sanity ranges, not exact targets: the class mean should fall within one standard deviation of them (attendance 86.2–100, GPA 1.6–3.6).
*means were sourced from Juan B. Cortes' research, "variation in the performance of high school early warning indicators accross districts and schools"*
Individual students never have names, and are classified by a student ID number
- The student IDs should always follow the format STU + student number (between 001 and 040) + 2030
Shuffle the 40 IDs with the seed, deal out archetypes in the counts given, then record which IDs got which archetype in a comment or a separate list. Also record which absence group each ID received.

Absence groups — assigned INDEPENDENTLY of archetype, by a separate seeded shuffle. A stable student can be in Group C or D; a declining student can start in Group A or B. Stable does not mean zero absences. Groups are defined by TOTAL days absent per 4-week block; scatter each block's days across its weeks:
  A: 14 students, 0 days absent per 4-week block (0 every week)
  B: 13 students, 1–2 days absent per 4-week block (most weeks 0, sometimes 1)
  C: 7 students, 3–4 days absent per 4-week block (usually 1 per week, sometimes 0 or 2)
  D: 6 students, 5–7 days absent per 4-week block (usually 1 or 2 per week, sometimes a run of 2–3 consecutive days)
Weeks 9–10 are a half block: use half the block totals, rounded (A: 0 days, B: 0–1 days, C: 1–2 days, D: 2–3 days).

Each student keeps their group for all 10 weeks, with ONE exception: an attendance-first or sudden-drop student may move ONE group heavier starting at their drop week (e.g. B → C), never more. Gradual-decline and recovery students do NOT change absence group — their decline is in grades only. No student may exceed 15 total absent days across the 10 weeks. Calculate attendance rate from days absent: (5 − days absent) ÷ 5 × 100. *This last section was written by Muse while it was teaching me how I need to phrase things to get the output I wanted. This includes the absence groups part and the assign students direction*

## Cohort distribution — 40 students, 10 weeks

14 of 40 students (35%) carry a struggle signal across three channels — grades, attendance, and teacher reports — and 1 more (the recovery student) struggles and rebounds within the window. That share is the union of three research pools, accumulated over a 10-week window: chronic absence at 21% of students in 2024–25 *Attendance Works + Johns Hopkins Everyone Graduates Center, 31 states, June 2026*, a 40% hidden-struggle pool *CDC Youth Risk Behavior Survey 2023: persistent sadness or hopelessness among high school students, most of it invisible in grade data*, and roughly 12% of students who ultimately fall off track *Cortes 2025, Maryland statewide*

- **Stable high — 9.** Baseline 90–97, stays in own normal range all 10 weeks. Never flagged.
- **Stable mid — 11.** Baseline 78–89, normal week-to-week wobble only. Never flagged.
- **Stable low — 5.** Baseline 62–74, flat. No change from own baseline, so only the absolute support floor catches them. Mirrors the ~12% who ultimately fall off track.
- **Gradual decline — 4.** Drifts down 1–3 points per week starting week 4–5, ending 8–15 points below own baseline by week 10. EVERY gradual-decline student must land in that 8–15 band (measured as baseline mean of weeks 1–3 vs. mean of weeks 8–10) — a drop of only 3–4 points is a failed generation, and so is a drop beyond 15.
- **Sudden drop — 3.** Baseline 94–96, drops to 80–84 over 3 consecutive weeks starting week 6 or 7, with exactly one teacher report during the drop. These parameters are per-student and must be verified: each sudden-drop student's weeks 1–3 mean must be 94–96 and their weeks 8–10 mean must be 80–84. Illustrative hero cases, not a population claim. *group for purposes of demo, not founded in research, though cases like this may exist*
- **Attendance-first drop — 3.** Attendance worsens first (moves to a heavier absence group) at `04-week` (week 4); grades begin dropping at `05-week` or `06-week`. Grades and attendance do not move independently.
- **Report-only — 3.** Grades stay inside their own baseline band and attendance stays normal for all 10 weeks. Assign these students to absence Group A or B only. The flag comes only from teacher reports: reports repeated over about 2 weeks, starting around week 6. In the 0/1 data, repeated reports represent observations accumulating across that student's teachers. Data-invisible, teacher-visible.
- **Recovery — 1.** Drops like a gradual decline in weeks 4–7 (weeks 4–7 mean at least 6 points below baseline), then rebounds to within 3 points of baseline by weeks 9–10. Their flag lowers as they recover.
- **Attendance-first drop with report -- 1.** Attendance worsens first (moves to a heavier absence group) at 01-week; grades begin dropping at 02-week or 03-week. Grades and attendance do not move independently. a teacher report is added in 03-week or 04-week
- **Weekly grade wobble:** each student's weekly grades vary randomly by about ±5 points around their base trajectory level. A single week within ±5 of baseline is normal noise, not an immediate flag.
	- grades are capped at 101 and floored at 0 after wobble is applied.

**Teacher reports include button metadata (`teacher_report`, `report_buttons`, `report_value`).** `teacher_report = 1` in a week means a teacher submitted a quick report for that student that week; `0` means none. `report_buttons` stores semicolon-separated observable behavior labels (empty when `0`), and `report_value` stores the integer sum of clicked button points (`Low = 1 pt`, `Mid = 2 pts`, `High = 5 pts`; `0` when no report). Which students get `teacher_report = 1` follows the archetype rules above (sudden drop: one during the drop; report-only: repeated over ~2 weeks starting around week 6; attendance-first-with-report: one in `03-week` or `04-week`; all other students: `0` in every week).

*written and researched in collaboration with Muse, who I gave explicit instructions to work as a socratic questioner and never replace my thinking. Sources validated by me.*

## Validation — the script must print these results, and if any check fails, adjust parameters and regenerate before delivering the CSV

1. Absence group roster: print how many students were dealt into each group — must be exactly A 14, B 13, C 7, D 6 — and the weeks 1–4 absence totals must match the group definitions (A students total 0 days, B total 1–2, C total 3–4, D total 5+ in weeks 1–4). Exception: a student whose group shift happens during weeks 1–4 (the attendance-first-with-report student, and any attendance-first student whose drop week falls in weeks 1–4) is checked against the heavier group they shifted into, not their dealt group.
2. Students at chronic-absence pace (5+ total absent days across the 10 weeks): expect roughly 11–14. This is deliberately higher than the 21% full-year chronic absence rate: Groups C and D together are 13 of 40 students (32.5%, matching the NCES share of students missing 3+ days in a month), and a student can run at chronic pace for one 10-week stretch without ending the full year chronically absent. The 21% figure is context for the project, not a target for this window.
3. Class means within one standard deviation of the Cortes targets: attendance 86.2–100, GPA 1.6–3.6.
4. Correlation between days_absent and grade: negative and clearly visible (stronger than −0.3).
5. Sudden-drop students: each one's weeks 1–3 mean is 94–96 AND weeks 8–10 mean is 80–84.
6. Gradual-decline students: each one ends 8–15 points below their own baseline.
7. Report-only students: grades within ±5 of baseline AND in absence Group A or B.
8. Recovery student: weeks 4–7 mean at least 6 points below baseline AND weeks 9–10 within 3 points of baseline.
9. Attendance-first-with-report student: teacher_report = 1 in 03-week or 04-week.
10. No grade below 0 or above 101; no student above 15 total absent days.