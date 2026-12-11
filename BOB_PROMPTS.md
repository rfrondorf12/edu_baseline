# IBM Bob Prompt Sequence (Token-Optimized)

Run these prompts in order inside IBM Bob in `/Users/reesefrondorf/Applied AI/AI 101/IBMbuild`. Keep each prompt focused so Bob builds cleanly without guessing.

---

## Prompt 0 (ONLY if `student_data.csv` is not yet updated with `report_buttons` & `report_value`)
> Read `dataset-gen-guide.md`. Update `generate_dataset.py` so it passes all 10 validation checks in `dataset-gen-guide.md`, sets `attendance_first_drop` shift week to `04-week`, and adds `report_buttons` (semicolon-separated observable labels) and `report_value` (`Low=1`, `Mid=2`, `High=5`) for rows where `teacher_report == 1` (using the button list in `BOB_CONTEXT.md` §4). Run `generate_dataset.py` and show the 10-check validation output.

---

## Prompt 1: Build & Verify `engine.py`
> Read `00_BOB_CONTEXT.md` carefully. Build `engine.py` and `test_engine.py` in `/Users/reesefrondorf/Applied AI/AI 101/IBMbuild` following every formula and rule in `00_BOB_CONTEXT.md` §2–§4.
>
> Requirements:
> - `engine.py` must have zero Streamlit imports and must NOT read the `archetype` column in flagging logic.
> - Implement `evaluate_cohort(df, current_week, extra_reports=None)` returning ranked flagged students, recovered students, and per-student baseline/history/reasons.
> - `test_engine.py` must run against `student_data.csv` at `10-week` (and `06-week`), assert no `"risk"` wording, verify cold-start behavior at `03-week`, verify recovery history preservation, and print a summary of flagged students by tier.
> - Run `python3 test_engine.py` and fix any issues until all tests pass.

---

## Prompt 2: Build Streamlit Dashboard `app.py`
> Read `00_BOB_CONTEXT.md` §5 and `01_ux_and_design_guide.md`. Build `app.py` in `/Users/reesefrondorf/Applied AI/AI 101/IBMbuild` importing `engine.py` and loading `student_data.csv`.
>
> Requirements:
> - Multi-view Python + Streamlit app (`st.session_state.page`) implementing all 9 wireframe pages in `01_ux_and_design_guide.md` (`Main`, `Admin Login`, `Teacher Login`, `Admin Home`, `Admin Flags`, `Student Profile`, `Teacher Note Detail`, `Teacher Dashboard`, `Teacher Report Form`).
> - Persistent `"Synthetic demo data"` badge, Week Scrubber (`01-week`..`10-week`, default `10-week`), and **strict role-scoped navigation** (`I am a teacher →` only unlocks Teacher screens; `I am an administrator →` only unlocks Admin screens; include a `Log Out / Back to Main` button to switch roles).
> - `Admin Flags` sorted by Tier (`High` > `Moderate` > `Soft`) then `priority_score`, with filters (`High/Moderate/Soft/Support Floor`, `teacher note`, `resolved`) and `view →` links to `Student Profile`.
> - `Student Profile` shows `student_id` (never real names), `Performance` chart vs. own Weeks 1–4 baseline, `History` table, clickable teacher note markers → `Teacher Note Detail`, and **Checked in / Dismiss with note / Snooze / + Add Note** in `st.session_state`.
> - `Teacher Report Form` uses the exact Low (`1 pt`), Mid (`2 pt`), and High (`5 pt`) observable-behavior buttons from `00_BOB_CONTEXT.md` §4, live score sum, and instant re-ranking on submit.
> - Render secondary wireframe links (`FAQs`, `Resources`, `About`, `Messages`) as lightweight static cards/expanders—do NOT build separate backend/sub-apps for them.
> - Verify with `python3 -c "import app"` (or `streamlit run app.py --server.headless true`) with zero runtime errors.



cd "/Users/reesefrondorf/Applied AI/AI 101/IBMbuild" && python3 -m streamlit run app.py