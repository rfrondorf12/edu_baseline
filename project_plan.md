# Project Plan — AI Builders Challenge North America

**For: IBM Bob and any other AI tool working on this project. Read this whole document before writing code. Where a section says NOT YET DEFINED, do not invent a solution — flag it and wait for Reese.**

---

## 1. The challenge

- **Event:** AI Builders Challenge North America, sponsored by IBM SkillsBuild, organized by BeMyApp.
- **Track:** AI for Good.
- **Prize pool:** $15,000 — Grand Prize $10,000, Runner-Up $3,000, Best AI for Good $1,000, Best Wildcard $1,000.
- **Hard requirement:** the prototype must be built **primarily with IBM Bob**. The project page explicitly asks how IBM Bob was used — keep notes/screenshots of Bob usage during the build.
- **Deadline:** There is a discrepancy in the official materials (one version of the rules says Dec 2, 2026, 5:00pm ET; the live event page says Dec 10, 2026, 5:00pm ET). **Plan and submit to the earlier date: Wednesday, December 2, 2026, 5:00pm ET.** Winners announced Dec 18, 2026, 2:00pm ET.
- **Judging criteria (each scored 1–5, max 20):** Technical Execution, Innovation, Challenge Fit & Real-World Impact, Feasibility & Implementation.
- **Entrant:** Reese Frondorf, solo. SCAD freshman, Applied AI major, Service Design minor.

## 2. The product concept

A plugin-style tool for schools that plugs into existing grade and attendance trackers and catches **high-performing students who are struggling but not failing** — students existing early warning systems miss because those systems use absolute thresholds (failing grades, chronic absence cutoffs), and a student who drops from a 95 average to an 82 never crosses any of them.

**Core mechanism — this is the product's defining idea, do not dilute it:**
The system flags students based on **their own data history, not universal cutoffs.** It learns a per-student baseline (typical grade level, normal variability, trend, attendance pattern, teacher-report pattern) and flags a change from *that student's own normal*.

Pitch line: **"No universal cutoff. The system learns what normal looks like for each student, and flags a change from that student's own normal."**

Population statistics are used ONLY to (a) calibrate the synthetic demo data and (b) set a secondary absolute support floor. They are **never** the flagging mechanism. Do not implement rules like "flag anyone below X% attendance" as the primary logic — that contradicts the concept.

**Ranking language:** flagged students are ranked by **check-in priority**, in descending order of magnitude of change from their own baseline. Never call this "risk." The output is a prioritized list for preventative human check-ins, not a prediction or a diagnosis.

## 3. How it works — the three signal channels

### Channel 1: Grades
Weekly grades per student. The system compares recent weeks against the student's learned baseline band. A single bad week inside normal variability is NOT a flag — flags require a sustained pattern (2+ data points deviating, or a clear trend). Normal weekly wobble is about ±5 points.

### Channel 2: Attendance
Weekly days absent / attendance rate, compared against the student's own attendance baseline. Patterns that matter: a shift to a heavier absence pattern than the student's own norm, and repeated consecutive-day absences (see Source 3). Attendance changes can precede grade changes by 1–2 weeks and should be treated as an earlier signal, not a lesser one.

### Channel 3: Teacher quick reports
Teachers can add a report to a student profile in ~30 seconds using **button selections of observable behaviors only** — never diagnoses, never causes. This feature exists because teachers report that formal reporting takes too long during the school day.
- **Button options & point values (decided 2026-12-02):**
  - **Low (`1 pt` each):** `Quiet / less class participation`, `Missing or late assignments`, `Distracted / off-task`
  - **Mid (`2 pts` each):** `Visibly fatigued / head down`, `Sudden drop in class engagement`
  - **High (`5 pts` each — auto-places student in High):** `Withdrawn from peers`, `Verbalized overwhelm / distress`, `Sudden behavioral shift`, `Requested help / expressed concern`, `Expressed suicidal ideation`, `Visible evidence of self-harm`
- **CSV representation:** `teacher_report` (`0/1`), `report_buttons` (semicolon-separated labels), `report_value` (integer sum of clicked button points).
- **Combination logic (decided):**
  - Button values sum to `report_value` (`0–2 pts` with a submitted report → **Soft** / lowest level, `3–4 pts` → **Moderate** / mid level, `5+ pts` → **High** / high level).
  - Report **plus** a data deviation (grades or attendance) → **bump up one priority tier** (or **High** if 2 channels / High button).
- On the dashboard, a flag must show its **source** ("teacher report submitted week 6", "grades down 12 points vs. own baseline over 3 weeks") — plain-language reasons, never an unexplained AI conclusion.

### Absolute support floor (secondary)
Students who are chronically low and flat — no change from baseline, so the change-detection channels never fire — are caught by a secondary absolute floor so the system does not only serve students who decline.
- **Defined (2026-12-01):** Triggers when mean grade `< 70` OR mean attendance `< 90%` (checked at each week). Floor-caught students land in the **Moderate / Soft** priority categories with a distinct **`"Support Floor"`** tag.

### Human-in-the-loop actions (dashboard)
For each flagged student, a teacher/admin can: mark as **checked in**, **dismiss with a note**, or **snooze**. Flags are prompts for a human conversation, not automated interventions. Nothing in the system contacts students or parents automatically.

### Cold start
A new student's baseline is established after **4 weeks (Weeks 1–4)**. During that 4-week window, change-detection channels are inactive ("Learning baseline") and only the absolute support floor applies.

## 4. Flagging and ranking logic — PARTIALLY DEFINED

Decided by Reese (2026-12-01):
- **Baseline window:** Established after **4 weeks (Weeks 1–4)** per student (mean grade and mean `days_absent` over Weeks 1–4).
- **Grade deviation threshold (Channel 1):**
  - **Minor/moderate drop:** Mean of last 2 weeks is `4–5.9` points below own baseline (`2+` weeks).
  - **Significant drop:** Mean of last 2 weeks is `>= 6` points below own baseline (`2+` weeks).
- **Attendance deviation threshold (Channel 2):** `2+` consecutive weeks with `days_absent` above the student's own baseline (`days_absent > baseline_absent_mean` for 2+ consecutive weeks).
  - **Chronic-absence escalation:** If attendance drops to or past the **10% chronic absence mark** (`<= 90%` attendance), the case is **always placed in Moderate or High** (never Soft).
- **De-escalation / recovery rule:** When a flagged student recovers (recent 2 weeks return within normal range of own baseline with no new absence spike or report), the flag clears back to **Normal / Baseline** while keeping **past flag history visible in the student's detail view**.
- **Priority tiers:**
  - **Soft:** Minor deviation (`4–5.9` pt drop or minor 1-channel shift) with no report, or repeated/low-value teacher report alone.
  - **Moderate:** Significant 1-channel deviation (`>= 6` pt grade drop or attendance shift), or 1 channel + low/mid report, or chronic-absence (`<= 90%`) / `"Support Floor"` cases.
  - **High:** Two channels with deviations (even with no report), and/or 1+ channel deviation + teacher report, or any student with a teacher report where the highest-value buttons are clicked.
- **Ranking formula:** Sort by **Tier** first (`High → Moderate → Soft`), then descending by magnitude of change from own baseline: `priority_score = max(0, baseline_grade - recent_2wk_grade) + max(0, recent_2wk_absent_avg - baseline_absent_avg) * 5`.

Still **open and must not be invented by any AI tool**:
- Teacher quick-report button options and their exact tier/value mappings (to be defined with Reese).
- How `teacher_report = 1` in the static CSV maps to button value when no live button click occurred.

What IS decided and must be honored by any implementation:
- Flags are based on deviation from the student's own baseline (see §2).
- Sustained pattern required — no single-week flags.
- Every flag carries a plain-language explanation of its source.
- Ranking is by magnitude of change from own baseline, framed as check-in priority.

## 5. Privacy and ethics model — non-negotiable

- The AI side of the system sees students **pseudonymously, by student ID number only**, plus grade history, attendance history, and report flags. Teachers/admins are the ones who see names and personal information.
- Teacher reports are editable only by the teacher who authored them and visible only to that student's teachers/admins.
- **Demo data is 100% synthetic.** No real student data is collected, used, or disguised anywhere in this project. Every student was generated by a documented, seeded script from published aggregate statistics.
- Required wording for the demo video, slides, and project page: **"All student data in this demo is synthetic and fictional. No real student records were used."** The dashboard itself must display a "Synthetic demo data" label.
- Correct legal framing: the demo is FERPA-safe because FERPA covers real education records and no real records exist here. The product is described as **"designed for FERPA-aligned handling"** — never claim the product is "FERPA compliant."
- The dataset contains **no demographic fields** (no race, gender, disability, income, language). Do not add any.
- One-liner for the project page: "Every student in this demo was generated by a documented script from published aggregate statistics. No real student data was collected, used, or disguised."

## 6. The demo dataset

Generated by a seeded Python script (`generate_students.py`, `random.seed(42)`) built in IBM Bob. Full generation rules live in Reese's dataset generation guide (`dataset-gen-guide.md`) — **that guide is the authoritative source for all dataset parameters**; this section is a summary only.

- **Shape:** 40 fictional students × 10 weeks = 400 rows.
- **Columns (as generated):** student_id (format: STU + 001–040 + 2030), archetype, week ("01-week"…"10-week"), grade (0–101; cap is 101 because extra credit exists), days_absent, attendance_rate (calculated: (5 − days_absent) ÷ 5 × 100), teacher_report (0/1).
- **Archetypes (counts):** stable high 9, stable mid 11, stable low 5, gradual decline 4, sudden drop 3 (hero cases: baseline 94–96 → 80–84), attendance-first drop 3, attendance-first drop with report 1, report-only 3, recovery 1. Total 40; 14 carry a struggle signal, plus the recovery student.
- **Absence groups (independent of archetype):** A 14 / B 13 / C 7 / D 6, defined by total days absent per 4-week block, from the NCES monthly absence distribution.
- **Key rules:** grades wobble ±5 around trajectory; declines must be sustained and land in their specified bands; report-only students deviate ONLY in teacher reports; never hand-edit CSV rows — change a parameter and regenerate with the same seed.
- **Validation:** the generator must print pass/fail for the guide's 10 validation checks (group roster and weeks 1–4 shape, chronic-pace count ~11–14, class means within one SD of Cortes targets, days_absent↔grade correlation stronger than −0.3, per-archetype band checks, caps). A CSV delivered without the validation printout is not accepted.
- **Known open items in the guide (Reese is aware; do not silently fix):** there is no validation check for the consecutive-absence pattern (Source 3). (`attendance_first_drop` drop week `W` is now locked to `04-week`.)

## 7. Research sources — the only sources this project cites

Reese's rules: no research older than 2021; AI research from the past 3–4 months only (one approved exception, Source 5); avoid COVID-impact-heavy research; peer-reviewed, .edu, or .gov sources (plus the Johns Hopkins analysis in Source 6, whose limits are disclosed). Do not cite any other sources, and do not cite Dai et al. or Shehu et al. (both evaluated and removed on 2026-11-28).

1. **IES / REL Southwest (2025)** — U.S. Dept. of Education handout on chronic absenteeism and Early Warning Systems. Chronic absence = missing 10%+ of the school year; EWS use Attendance, Behavior, Course performance (ABC indicators). Used for: definitions and structure. https://ies.ed.gov/rel-southwest/2025/01/handout-strategies-address-chronic-absenteeism
2. **Cortes (April 18, 2025)** — Johns Hopkins School of Education / Maryland Longitudinal Data System Center. 214,870 first-time 9th graders, 207 schools. Grade 9 mean attendance 94.2% (SD 8.0), mean GPA 2.6 (SD 1.0), on-time graduation 87.7%. Core finding: early warning indicators perform differently across schools — the sourced argument against universal cutoffs and for per-student baselines. Used for: calibration sanity ranges and the core argument. https://mldscenter.maryland.gov/uat/egov/Publications/ResearchSeries/2025/April/EarlyWarningSystems_Cortes.pdf
3. **Marshall (July 5, 2024)** — Urban Science / MDPI, Auburn University authors. Strongest attendance indicator: missing 3+ consecutive days repeatedly in the first 12 weeks. Small, specialized sample (n=224, one alternative charter HS) — used as a pattern choice, honestly labeled, not a general rule. https://www.mdpi.com/2413-8851/8/3/78
4. **NCES, U.S. Dept. of Education, Digest 2023, Table 227.52 (2022 data)** — Grade 8 students absent in the last month: 34.6% 0 days, 33.5% 1–2, 16.3% 3–4, 15.7% 5+. Student self-reported via NAEP questionnaire, so used for rough absence shape only. https://nces.ed.gov/programs/digest/d23/tables/dt23_227.52.asp
5. **Xia & Chen (July 22, 2026)** — Frontiers in Education. Explainable AI early warning with teacher judgment, in-person secondary schools (497 Grade 11 students, four Indonesian schools). Adding teacher judgment measurably improved the model; SHAP explanations; fairness checked across genders; model did NOT generalize to unseen schools (supports local/per-student baselines). The project's sole AI source; approved exception to the AI recency window. Used for: the teacher-report channel, explainable flags, fairness position. https://www.frontiersin.org/journals/education/articles/10.3389/feduc.2026.1881571/full
6. **Attendance Works + Everyone Graduates Center, Johns Hopkins University (June 2026)** — chronic absence was 21% of students in 2024–25 across 31 states with state-reported data (independent compilations put it at 21–23%). Not peer-reviewed; 31 states, not 50. Used as context for the size of the attendance-struggle pool, NOT as a generation target. https://www.attendanceworks.org/reducing-elevated-school-levels-of-chronic-absence-urgent-and-still-within-our-reach/
7. **CDC Youth Risk Behavior Survey 2023 (.gov)** — 40% of U.S. high school students reported persistent feelings of sadness or hopelessness (53% female, 28% male). Used for: the hidden-struggle pool behind the report-only archetype — most of it never appears in grade or attendance data. https://www.cdc.gov/healthy-youth/mental-health/

**Bias/diversity position (for slides):** calibration numbers come from the two broadest samples (statewide Maryland, national NCES); the dataset has no demographic inputs; flagging compares each student only to their own history. Slide sentence: "Calibration targets are drawn from statewide and national samples; the model itself uses no demographic inputs and evaluates each student only against their own history."
**Honest gap, stated openly:** no source studied this product's actual target population (high-performing students who slip). The literature predicts dropout/failure; reframing it for high performers is Reese's innovation claim, unvalidated by prior research.

## 8. Deliverables (what submission requires)

Submission = a **published Project Page** on the BeMyApp platform (https://aibuilderschallenge-na-platform.bemyapp.com/#/projects). Publishing the page IS the submission. The page must include:
1. Team members (Reese, solo).
2. **IBM SkillsBuild certificate** — Reese completed the required course ("How IBM Bob and AI Tools Are Changing the Way Solutions Are Built") on Nov 24, 2026. Certificate upload to the project page is still pending Reese's download confirmation — **do not mark this done until the file is in hand.**
3. Project overview: the problem, the AI/technical approach, and **how IBM Bob was used**.
4. A functioning prototype built primarily with IBM Bob, reading the synthetic dataset.
5. A narrated demo video, **3 minutes maximum**, showing the "Synthetic demo data" label and including the required synthetic-data line (§5).
6. Presentation slides, citing the §7 sources (Source 5 for AI design; Sources 1–3 for early-warning indicators), **plus a slide/callout noting Supabase / SIS connection as the practical production integration path** (demo prototype reads `student_data.csv` + local state directly).
- Note: the exact in-platform form fields are behind login and have not been verified yet. Reese will open the form while logged in before submission.

## 9. Build order and workflow

- **Tool roles (decided by Reese):** IBM Bob builds the prototype and interface (challenge requirement). Planning/spec/documentation files are written outside Bob. The dataset generator is Python, built in Bob.
- **Order of work:** (1) dataset generation + validation [done, pending final regeneration with the current guide], (2) flagging/ranking spec [Reese to write — §4], (3) dashboard/prototype build in Bob, (4) demo video, (5) slides, (6) project page + submit.
- **Working sessions:** Tue Dec 1, 2026 — finish prototype + video + slides 5:30–7:15pm; publish project page + submit 8:15–9:00pm. Deadline Dec 2, 5:00pm ET (§1).
- **Reese's working rules for any AI tool on this project:** her ideas and design decisions are hers — question and pressure-test them, do not originate replacements. Never hand-edit generated data. If a spec detail is missing, ask or mark it NOT YET DEFINED — never fill it in silently.

## 10. Open decisions — owned by Reese, do not invent

1. Product name: **EduBaseline** *(decided 2026-12-04; taglines: "Data that starts a conversation" / "Built to measure students against themselves, not the crowd").*
2. Whether to add a validation check for the consecutive-absence pattern (§6).
3. Exact BeMyApp project page form fields (pending Reese opening the form logged in, §8).
4. SkillsBuild certificate upload (pending the file, §8).
