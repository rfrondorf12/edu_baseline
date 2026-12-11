# IBM Build — AI Use Log

**Project:** AI Builders Challenge North America (IBM SkillsBuild / BeMyApp)  
**Owner:** Reese Frondorf  
**Purpose:** Transparent log of AI tool usage during planning, spec finalization, dataset verification, and IBM Bob build.

---

## 2026-11-24 — Concept Development & Evaluation (Muse)

- ****21:01 ET — Challenge intake:****
- - Reese pasted the AI for Good sponsor page link and directed the work: evaluate the challenge and develop her entry concept in this chat.
    - Muse verified the challenge facts (IBM SkillsBuild / BeMyApp, $15,000 pool, IBM Bob requirement, deliverables) and evaluated fit and uniqueness: the idea alone was not unique; the differentiated combination was high performers + relative-to-self baseline + 30-second teacher reports.
- ****21:11–21:28 ET — Concept locked (Reese's direction):****
- - Reese confirmed and saved the concept: a school plugin catching high-performing students who are struggling but not failing.
    - Reese originated and directed the core mechanism: ****"The AI role would be to flag students based on their own data history rather than just thresholds and established stats."**** Muse pressure-tested it as a Socratic questioner (cold start, sustained-pattern requirement, implementation honesty) but did not originate the direction.
    - Reese added the teacher quick-report channel (button selections of observable behaviors only, because reporting takes too long during the school day) and the synthetic-data-only demo decision.
    - Muse contributed framing language under her direction: "check-in priority" instead of "risk," and "designed for FERPA-aligned handling" instead of "FERPA compliant."

## 2026-11-24 – 2026-11-28 — Source Vetting Under Reese's Rules (Muse)

- Reese set the source rules and enforced them throughout: peer-reviewed, .edu, or .gov only; nothing older than 2021; AI research from the past 3–4 months only; avoid COVID-heavy research.
- ****Reese redirected the criteria (2026-11-28, 21:57 ET):**** added the requirement that AI research come from in-person schools, K through higher education. Consequence: Dai et al. was removed at her direction (online adult-learner data); Shehu et al. was dropped (abstract only, population unverifiable).
- Muse researched, verified, and documented the final 5-source list (IES 2025, Cortes 2025, Marshall 2024, NCES Table 227.52, Xia & Chen 2026) with pitfalls and honest limits for each, and delivered per-source reading goals in the order Reese would work through them.
- ****Reese pushed back and Muse corrected itself (2026-11-28):**** Muse verified the NCES table's student self-reported basis (NAEP Grade 8 questionnaire) only after Reese's use case required knowing it; the Grade 8 choice and its rationale were documented at her request.

## 2026-11-28 – 2026-11-29 — Dataset Design, Guide Iterations & CSV Audits (Muse)

- Reese authored her own dataset generation guide; Muse's role was auditing, arithmetic, and wording she could paste in herself.
- ****Reese's decisions recorded by Muse:**** grades capped at 101 (extra credit exists); weekly grade wobble ±5; teacher reports kept as a 0/1 flag "for now" (2026-11-29, 01:53 ET — later superseded by her Dec 2 button-metadata decision); recovery archetype count = 1; seed 42 reproducibility.
- ****Reese pushed back on a source (2026-11-29, 00:50 ET):**** challenged the Attendance Works figure as "a blog article." Muse verified it (Johns Hopkins co-authorship, published methodology and data, independent convergence at 21–23%) and Reese decided: use 21% for data generation.
- ****Muse's own error, caught and corrected by Muse (2026-11-29, 02:02 ET):**** the chronic-absence validation target (7–9) was mathematically incompatible with the NCES group sizes; corrected to 11–14 with the reasoning documented for Reese.
- ****Reese enforced a hard rule against Muse (2026-11-29, 00:42 ET):**** Muse created a spec file and edited her plan after she asked only for wording optimization. Reese objected — "Bro I never told you to make anything" — and Muse trashed the file and reverted the edit in the same turn. From that point, Muse delivered all wording as copy-pasteable chat text only, and Reese pasted it into her own files herself.
- Muse audited both CSV generations Bob produced (Nov 29, 01:45 and 02:00 ET) against the guide's checks and reported pass/fail per archetype without editing any data.

## 2026-11-29 — Guide Rewrite & Final Audit (Muse)

- At Reese's request ("Yes, and tell me which sentences to delete"), Muse delivered the three fix sentences as paste-ready text naming the exact sentences they replaced; when Reese then directly asked for a full rewrite, Muse returned the complete guide as copy-pasteable chat text — Reese pasted it into her own file.
- Muse audited Reese's uploaded guide against the source data, the expected output shape, and her project goals: all statistics matched their sources and all checks were simultaneously passable for the first time; three nits flagged (unbounded attendance-first drop week — later closed by Reese locking W = 04-week; no Marshall-pattern validation check; no explicit column list).

## 2026-12-01 — Project Plan Compilation & Dataset Diagnosis (Muse)

- ****At Reese's direct request****, Muse compiled `project_plan.md` from everything in this chat (concept, dataset summary, sources, deliverables, workflow), explicitly marking every instructional gap as NOT YET DEFINED rather than inventing content — including the flagging spec Reese later locked on Dec 1–2.
- Muse diagnosed why Bob's earlier CSV still showed "big flaws" (explained at Reese's request in plain language): the generator script had been written from an older draft of the guide — an outdated cook following an old recipe — and wrote the exact re-brief instruction for Reese to give Bob.
- Muse validated Bob's regenerated CSV (Dec 1, 20:39 ET): heroes, gradual declines, recovery, combined case, and class-level checks all passed for the first time; three close-but-not-exact items reported honestly (correlation −0.309, check 1 off by one student, attendance-first timing). Muse's recommendation: freeze the dataset.

## 2026-12-01 — Pre-Build Spec Lock & Context Kit Preparation (Antigravity)

- ****20:02–20:08 ET — Project audit & dataset diagnostic:****
- - Reviewed `project_plan.md`, `dataset-gen-guide.md`, `generate_dataset.py`, and `student_data.csv`.
    - Ran a read-only Python inspection on `student_data.csv` against the 10 validation rules in `dataset-gen-guide.md` and flagged mismatches in the earlier CSV (`sudden_drop` means, `gradual_decline` bounds, `recovery` dip, `attendance_first_drop` baseline clarity).
- ****20:15 ET — Step 1 locked (Reese's decision):****
- - Reese began updating the dataset and locked `attendance_first_drop` drop week `W` = `04-week`.
- ****20:21 ET — Step 2 locked (Reese's decisions):****
- - Baseline & cold-start window: ****Weeks 1–4**** (4 weeks; cold start shows learning state and applies absolute floor only).
    - Grade deviation threshold: ****mean of last 2 weeks**** **`**>= 6**`** ****points below own baseline****.
    - Attendance deviation threshold: **`**2+**`** ****consecutive weeks with**** **`**days_absent**`** ****above own baseline****.
    - Recovery / de-escalation rule: ****clears back to Normal / Baseline**** when recovered, with ****past flag history preserved in the student's detail view****.
    - Updated `dataset-gen-guide.md` and `project_plan.md` to reflect these locked decisions.
- ****20:34 ET — Step 3 locked (Reese's decisions):****
- - Priority tiers defined (`Soft`, `Moderate`, `High`) incorporating teacher-report button values (low / mid / high; highest-value button auto-places in `High`).
    - Ranking formula locked: Tier first (`High → Moderate → Soft`), then descending by `priority_score = max(0, baseline_grade - recent_2wk_grade) + max(0, recent_2wk_absent_avg - baseline_absent_avg) * 5`.
    - Absolute support floor locked: mean grade `< 70` OR mean attendance `< 90%` (checked any week), landing in `Moderate` / `Soft` with a distinct `"Support Floor"` tag.
    - Updated `project_plan.md` with Step 3 decisions.
- ****20:38 ET — Step 4a locked (Reese's decisions):****
- - 1-channel deviations with no report fire in `Soft` (`4–5.9` pt grade drop for 2+ weeks) or `Moderate` (`>= 6` pt significant drop for 2+ weeks); 2-channel deviations with no report land in `High`.
    - Chronic-absence escalation: attendance dropping to/past `10%` absence (`<= 90%` attendance) always moves the case to `Moderate` or `High`.
    - Updated `project_plan.md`.

## 2026-12-02 — Dataset Generator Rewrite, Spec Lock & Bob Context Kit

- ****~01:12 ET —**** **`**generate_dataset.py**`** ****rewritten from scratch (IBM Bob):****
- - Rewrote script to match current `dataset-gen-guide.md` exactly: absence groups dealt by 4-week block totals (half-block for weeks 9–10), `attendance_first_drop` shift week fixed to `04-week`, stable students allowed in any absence group, no universal grade penalty tied to `days_absent`.
    - Added all 10 validation checks with pass/fail output; iterated parameters until all 10 passed.
- ****08:22 ET — Step 4b & Step 5 locked (Reese's decisions):****
- - Quick-report buttons & point values finalized:
    - - Low (`1 pt`): `Quiet / less class participation`, `Missing or late assignments`, `Distracted / off-task`
        - Mid (`2 pts`): `Visibly fatigued / head down`, `Sudden drop in class engagement`
        - High (`5 pts`, auto-High): `Withdrawn from peers`, `Verbalized overwhelm / distress`, `Sudden behavioral shift`, `Requested help / expressed concern`, `Expressed suicidal ideation`, `Visible evidence of self-harm`
    - Dataset updated to include button metadata (`report_buttons`, `report_value`).
    - Tech stack locked: ****Python + Streamlit**** to minimize IBM Bob token usage.
    - Updated `dataset-gen-guide.md` and `project_plan.md`, and generated `BOB_CONTEXT.md` + `BOB_PROMPTS.md`.
- ****08:24 ET — Report score thresholds confirmed (Reese):****
- - `0–2 pts` (with submitted report) = lowest level (`Soft`), `3–4 pts` = mid level (`Moderate`), `5+ pts` = high level (`High`, automatic). Updated `BOB_CONTEXT.md` and `project_plan.md`.
- ****08:27 ET — Dataset button metadata verified (Antigravity):****
- - Inspected `student_data.csv` (400 rows, 9 columns including `report_buttons` and `report_value`). All 10 `teacher_report == 1` rows have valid observable-behavior labels and exact point sums (`1`, `3`, `5`, `6`); 0 stray values on `teacher_report == 0` rows.
- ****08:36 ET — Data source & slides note locked (Reese):****
- - Prototype uses ****Option A**** (`student_data.csv` + local JSON/session state) for speed, reliability, and token efficiency.
    - Added reminder in `project_plan.md` §8 to include ****Supabase / SIS connection**** as the practical production integration path in the presentation slides.
- ****08:53 ET — All 9 UX wireframes & Streamlit multi-view routing synced (Antigravity):****
- - Read the 5 remaining wireframe screenshots in `/Users/reesefrondorf/Applied AI/AI 101/` (`Admin Flags`, `Student Profile`, `Teacher Note Detail`, `Teacher Dashboard`, `Teacher Report Form`) and filled out all component specs in `01_ux_and_design_guide.md`.
    - Updated `01_ux_and_design_guide.md`, `00_BOB_CONTEXT.md`, and `BOB_PROMPTS.md` to implement all 9 wireframe views in ****Python + Streamlit**** (`st.session_state.page` routing).
- ****~13:25 ET —**** **`**report_buttons**`** ****and**** **`**report_value**`** ****added (IBM Bob):****
- - Added `report_buttons` (semicolon-separated observable labels from BOB_CONTEXT.md §4) and `report_value` (integer point sum; Low=1, Mid=2, High=5) to all `teacher_report == 1` rows.
    - Isolated button RNG to seed 100 so it does not disturb grade/absence sequences; all 10 validation checks continue to pass.

## 2026-12-02 — Deadline Correction (Reese redirected)

- ****Reese corrected the project deadline:**** the IBM project is due ****5:00pm ET on December 10****, not December 2. The Dec 2 date had come from an older Official Rules version that Muse's records had conservatively targeted.
- Muse updated the deadline in `project_plan.md`, the goal notes, and memory the same turn, and Reese chose to keep that day's 9:45am block as a relaxed build session.

## 2026-12-04 — Brand Identity, Core IBM Bob Build & Visual Refinement

- ****16:38 ET — Brand & Taglines synced (Reese + Antigravity):****
- - Platform Name: ****EduBaseline****
    - Brand Defining Words: __Preventive, Connection, Personalized, Care__
    - Brand Colors: `#4E5166` (Charcoal), `#ED6A5A` (Vibrant Coral), `#FFE5D4` (Powder Petal), `#87BBA2` (Muted Teal), `#F4B860` (Honey Bronze)
    - Taglines selected: __"Data that starts a conversation"__ and __"Built to measure students against themselves, not the crowd"__
    - Synced brand name, SVG logo paths, palette, and taglines into `00_BOB_CONTEXT.md`, `project_plan.md`, and `ibm_build_ai_use_log.md`.
- **16:53 ET — Role-scoped navigation rule locked (Reese):**
  - `I am a teacher →` grants access strictly to Teacher screens; `I am an administrator →` grants access strictly to Administrator screens. Updated `00_BOB_CONTEXT.md`, `01_ux_and_design_guide.md`, and `BOB_PROMPTS.md`.
- **16:54 ET — Demo login behavior locked (Reese):**
  - `Admin Login` and `Teacher Login` accept text input, and clicking `Log In →` proceeds even with empty fields for smooth demo flow. Updated `00_BOB_CONTEXT.md` and `01_ux_and_design_guide.md`.
- **17:01 ET — Audit & token-saver fix applied (Reese + Antigravity):**
  - Audited `00_BOB_CONTEXT.md`, `01_ux_and_design_guide.md`, `BOB_PROMPTS.md`, and `student_data.csv` (flagged 4 logic/data edge cases + 1 token-saver guardrail).
  - Applied Fix #5 in `BOB_PROMPTS.md`: render `FAQs`, `Resources`, `About`, and `Messages` as lightweight static cards/expanders.
- **~17:05–17:15 ET — Core Engine, Tests & Base Streamlit Prototype (`engine.py`, `test_engine.py`, `app.py`) (IBM Bob):**
  - **Prompt 1 (`engine.py`, `test_engine.py`):** Built `engine.py` following `00_BOB_CONTEXT.md` §2–§4 with zero Streamlit imports and without reading `archetype` in flagging logic; implemented `evaluate_cohort(df, current_week, extra_reports=None)` (Weeks 1–4 baselines, cold start, 3 signal channels, Absolute Support Floor, Check-In Priority ranking, recovery with preserved `flag_history`, and plain-language explanations); built `test_engine.py` and verified all checks against `student_data.csv` (`10-week`, `06-week`, `03-week`, recovery history, and no `"risk"` wording).
  - **Prompt 2 (Base `app.py`):** Built the base multi-view Python + Streamlit prototype (`st.session_state.page` routing) importing `engine.py` and loading `student_data.csv`, implementing all 9 wireframe pages (`Main`, `Admin Login`, `Teacher Login`, `Admin Home`, `Admin Flags`, `Student Profile`, `Teacher Note Detail`, `Teacher Dashboard`, `Teacher Report Form`), the persistent `"Synthetic demo data"` badge, Week Scrubber (`01-week`–`10-week`, default `10-week`), strict role-scoped navigation with `Log Out / Back to Main`, `Admin Flags` sorting/filtering, `Student Profile` baseline chart, history table, teacher note markers, and human-in-the-loop actions (`Checked in`, `Dismiss with note`, `Snooze`, `+ Add Note`), plus `Teacher Report Form` Low (`1 pt`), Mid (`2 pt`), and High (`5 pt`) buttons with live score sum and instant re-ranking, and lightweight static cards/expanders for secondary items.
- **17:15 ET — Report persistence rule updated (Reese + Antigravity):**
  - Updated `engine.py` (`_active_report_value`) and `00_BOB_CONTEXT.md` so teacher reports from weeks `<= w` stay active until resolved.
- **19:19 ET — Visual design updated to match `video-references/site-main-page.mov` (Reese + Antigravity):**
  - Inspected `video-references/site-main-page.mov` and updated `01_ux_and_design_guide.md`, `00_BOB_CONTEXT.md`, and `app.py` with the Deep Navy (`#0E234E`), Sky Blue (`#78B9F7`), Soft Peach (`#FBE4D2`) gradient system, floating pill nav bar, `Space Mono` typography, peach semi-circle stat arch, and CSS animations.
- **19:25 ET — Interactive pill nav animation synced with `video-references/site-main-page-menu.mov` (Reese + Antigravity):**
  - Updated `01_ux_and_design_guide.md` and `app.py` so the `About · FAQs · Demo` white pill indicator smoothly transitions across tabs on hover/focus (`#top-hook`, `#faqs-section`, `#welcome-section`).
- **20:08 ET — Combined Student Profile graph + `!` timeline hover notes (`teacher-notes-on-timeline-ux.mov`) (Reese + Antigravity):**
  - Combined Grade % (right axis), Days Absent (left axis), own Weeks 1–4 baselines, and `!` teacher-note markers into a single dual-axis `vega_lite_chart` with right-side series toggles.
  - Added the circular `!` timeline markers with the rounded speech-bubble hover preview matching `teacher-notes-on-timeline-ux.mov` and click-to-open `teacher_note_detail`.
- **22:03 ET — Main-page `Log in →` button UX (`log-in-button-ux.mov`) (Reese + Antigravity):**
  - Updated the main-page `Log in →` button in `app.py` to use a `C_PEACH` (`#FBE4D2`) left circle that expands into a full pill on hover with `C_NAVY` (`#0E234E`) text and a frosted backdrop.

## 2026-12-05 — FAQ Page, Main Page Cleanup & Search Bar UX

- **16:33 ET — Main page footer cleanup (Reese + Antigravity):**
  - Removed the bottom `footer_login` button and `render_footer` navy strip on `page_main`, changing `.stApp:has(#top-hook)` background to `C_SKY` (`#78B9F7`) to blend with the closing gradient.
- **16:41–17:07 ET — Dedicated FAQ page + Works Cited (Reese + Antigravity):**
  - Added `page_faqs()` in `app.py` with dropdown answers pulled from `project_plan.md` and `00_BOB_CONTEXT.md` (how the system works, student data protection plan, what makes EduBaseline unique, school responsibilities, Support Floor, synthetic demo data) and added `"7. Sources and references"` from `felicity_agent/works_cited/cited_12-05-26.md`.
  - Wired all FAQ entry points (`top_bar` nav, closing scene menu, main-page expander, admin drawer, Admin Home, Teacher Dashboard) to `page_faqs`, and set the FAQ banner heading to `C_NAVY`.
  - Fixed `.edu-nav-track` `FAQs` hover/pill UI by removing the overlaid button and routing via `<a href="?page=faqs" target="_self">` + `st.query_params`.
- **17:22 ET — Search bar UX (`search-bar-ux.mov`) (Reese + Antigravity):**
  - Scoped `#search-bar-marker` CSS to all `top_bar` search inputs so clicking anywhere inside the search box focuses `<input>`, with pill-to-rectangle focus morph and animated blue bottom underline.

## 2026-12-06 — Menu Morph, Teacher Form Inputs & GitHub Push

- **00:19 ET — Animated menu toggle (`menu-ui-click-functions.mov`) (Reese + Antigravity):**
  - Replaced the text `"☰ Menu"` / `"× Close Menu"` button in `top_bar` with `.edu-menu-toggle`, morphing three `C_NAVY` bars into `×` on click.
- **00:27–00:37 ET — Teacher Report Form student inputs (`input-text-boxes-ux.mov`) (Reese + Antigravity):**
  - Styled the student name `st.selectbox` and `Student #:` `st.text_input` with underline focus bars, set `index=None` with type-ahead filtering and navy blue typed text (`C_NAVY`), and synced `st.session_state["autofill_stu_id"]` so `Student #:` autofills on selection.
- **00:49–00:56 ET — Clean typography across all pages (Reese + Antigravity):**
  - Removed all Markdown inline-code backticks across `app.py` (FAQ dropdowns and timeline note caption) so no green/black code highlights render.
- **00:58–01:14 ET — GitHub push (Reese + Antigravity):**
  - Added `demo_recordings/` to `.gitignore` (files exceeded GitHub's 100 MB limit) and pushed `IBMbuild` (`7d8e0d9`) to `https://github.com/rfrondorf12/edu_baseline.git`.

## 2026-12-06 — Main Page & Role Menu UI Follow-up

- **01:15 ET — Main-page slide and navigation refinements (Reese + Codex):**
  - Kept the desktop page transitions and slide content aligned with the supplied site-main-page reference; refined the Welcome slide layout, color, and spacing, plus the baseline-number slides’ readability and demo disclaimer.
  - Centered the top navigation while preserving its size and layout.
- **01:15 ET — Admin/teacher menu drawer and toggle UX (Reese + Codex):**
  - Refined the role-aware drawer as a floating overlay with expandable page links, including About, FAQs, and the story placeholder. Removed the redundant menu box and kept the full circular toggle as the click target.
  - Matched the toggle’s three navy strokes to the reference’s hamburger-to-X open/close motion, and replaced conflicting menu-header styling so drawer section headers stay white with navy text and the title retains its brand gradient across pages.
  - Kept these changes scoped to interface styling; dataset and data-processing behavior were not changed.
- **01:26 ET — All Rights Reserved `LICENSE` added (Reese + Antigravity):**
  - Added an `All Rights Reserved` `LICENSE` file to `IBMbuild` and pushed (`1c04850`) to `origin/main` so the repository carries explicit copyright protection.

## 2026-12-09 — Helplines & Resources Page (Reese + IBM Bob)

- **~20:48 ET — `page_helplines()` added to `app.py` (IBM Bob):**
  - Added a new full Helplines & Resources page (`page_helplines`, registered as `"helplines"` in `PAGE_MAP`).
  - Page includes 5 helplines (988 Suicide & Crisis Lifeline, Crisis Text Line, SAMHSA National Helpline, The Trevor Project, NAMI Helpline) sourced from `helplines-info.md`, each with contact info, description, an external link, and a collapsible "What to expect when contacting…" dropdown with detailed call/text expectations.
  - 5 additional resource links added in a secondary section (HelpGuide, Active Minds, 988 Lifeline, CDC Mental Health).
  - Page is role-aware: back button routes to Admin Home, Teacher Dashboard, or Main Page depending on session role; `top_bar` respects `show_search` and `show_menu_btn` for each role.
  - Wired all existing resources entry points to the new page: **Drawer → 02 Resources → Helplines** (`drawer_resource_helplines`) previously routed to a `menu_placeholder`; now routes to `go("helplines")`. **Admin Home → `resources →` expander** gained a new `"View Helplines →"` button routing to `go("helplines")`.
  - "Studies" drawer entry retained as `menu_placeholder` (placeholder for a future Research Studies page).

## 2026-12-11 — Deployment & Hosting Guidance (Reese + Antigravity)

- **17:13–17:19 ET — Free prototype hosting workflow verified (Reese + Antigravity):**
  - Verified `requirements.txt` and `.streamlit/config.toml` in `IBMbuild` for Streamlit Community Cloud (`share.streamlit.io`) deployment from `rfrondorf12/edu_baseline` (`main` branch, `app.py`), enabling automatic redeploys on `git push` from future AI edits.

