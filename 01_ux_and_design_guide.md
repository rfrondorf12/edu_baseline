
# How to use this guide


# Site Pages
These pages are implemented as a **Python + Streamlit** multi-view app (`app.py`, using `st.session_state.page` and `st.session_state.role` routing) for the prototype/demo. *(HTML/GitHub/Vercel deployment is a future production option.)*
- **Role Isolation Rule:** Pressing **`I am a teacher →`** on the Main page only grants access to Teacher views (`Teacher Log in`, `Teacher Dashboard`, `Teacher Report Form`). Pressing **`I am an administrator →`** only grants access to Administrator views (`Admin Log in`, `Admin Home`, `Admin Flags`, `Student Profile`, `Teacher Note Detail`). Switching roles requires logging out / returning to Main or using the login page switch link.

# Wireframes
## Main site page (before login)
![[Screenshot 2026-12-02 at 8.31.25 AM.png]]
- **Top Bar:** Logo (top-left), hamburger menu icon (top-right).
- **Hero Section:** `"Welcome"` heading, short subtitle/description lines, two primary pill CTA buttons side by side: **`I am an administrator →`** and **`I am a teacher →`**.
- **What is this:** Brief explanation section of the tool.
- **By the numbers (row 1):** 3 stat callouts with icons/numbers.
- **Reviews and mentions:** Short quote/mention block.
- **By the numbers (row 2):** 3 additional stat/impact callouts.
- **Footer:** `made by:` / `contact info:` on the left; two pill buttons on the right: **`request a demo →`** and **`FAQs →`**.

## Administrator Login Page
![[Screenshot 2026-12-02 at 8.40.07 AM.png]]
- *Accessed from `"I am an administrator →"` on the main site page.*
- **Top Bar:** Logo (top-left), hamburger menu icon (top-right).
- **Centered Login Card:**
  - Heading: **`Administrator Log In`** + short subtitle line.
  - Input: **`Email or Admin ID`**
  - Input: **`Password`** (with show/hide eye toggle)
  - Row: **`Remember me`** checkbox (left) + **`Forgot password?`** link (right)
  - Primary pill CTA: **`Log In →`** *(accepts text in Email/ID and Password, but allows clicking `Log In →` even when fields are blank for smooth demo flow)*
  - Switch link below: `Teacher?` **`Log in here →`**
- **Footer:** `made by:` / `contact info:` (left), `School / org info` (center).

## Teacher Log in Page
![[Screenshot 2026-12-02 at 8.41.03 AM.png]]
- *Accessed from `"I am a teacher →"` on the main site page.*
- **Top Bar:** Logo (top-left), hamburger menu icon (top-right).
- **Centered Login Card:**
  - Heading: **`Teacher Log In`** + short subtitle line.
  - Input: **`Email or Teacher ID`**
  - Input: **`Password`** (with show/hide eye toggle)
  - Row: **`Remember me`** checkbox (left) + **`Forgot password?`** link (right)
  - Primary pill CTA: **`Log In →`** *(accepts text in Email/ID and Password, but allows clicking `Log In →` even when fields are blank for smooth demo flow)*
  - Switch link below: `Administrator?` **`Log in here →`**
- **Footer:** `made by:` / `contact info:` (left), `School / org info` (center).

## Administrator Home Page
![[Screenshot 2026-12-02 at 8.42.19 AM.png]]
- **Top Bar:** Logo (left), search bar (`Search by student name or student #` — in synthetic demo, search by `student_id`), hamburger menu icon (right) that toggles a **vertical open menu drawer**.
- **Vertical Open Menu Drawer:**
  - **FLAGS:** `> high / urgent`, `> mid.`, `> watch` *(maps to High / Moderate / Soft)*, `> w/ teacher note`
  - **RESOURCES:** `> helplines`, `> studies`
  - **ABOUT:** `> how it works`, `> who made it`, `> FAQs`
  - **MESSAGES:** `> w / Teachers`, `> w / Parents` *(manual staff communication only — no automated student/parent contact)*
- **Main Content:**
  - **Summary Banner Card:** Circular `%` metric + **`Percent of students ID'd as struggling`** + **`view flags →`** pill button.
  - **Bottom Two-Column Grid:**
    - **Left — `FAQS` card:** `How flagging works →`, `What remains school's responsibility? →`, `Resource page →`, `How student data is protected →`
    - **Right — `resources →` button** above a **`messages` card** (filter icon + message preview rows).
- **Footer:** `made by:` / `contact info:` (left), `School / org info` (center).

## Administrator View of Flags
![[Screenshot 2026-12-02 at 8.48.43 AM.png]]
- **Top Bar:** Logo (left), search bar (`Search by student name or student #` — `student_id` in synthetic demo), hamburger menu icon (right).
- **Left Sidebar — Filter Options:**
  - `Flag types` checkbox + sub-checkboxes (`High / Urgent`, `Moderate`, `Soft / Watch`, `Support Floor`)
  - `teacher note` checkbox
  - `resolved` checkbox (includes `Recovered` / `Checked in` / `Dismissed`)
- **Main Table:**
  - Columns: **`Student #`**, **`Flag type`** (tier + plain-language reason/tag), **`teacher note?`** (checkbox/indicator), and **`view →`** pill button.
  - Clicking **`view →`** navigates to that student's **Student Profile Page** for that specific flag.

## Administrator View of Student Profiles
![[Screenshot 2026-12-02 at 8.49.09 AM.png]]
- **Top Bar:** Logo (left), search bar (`Search by student name or student #`), hamburger menu icon (right).
- **Student Header:** Avatar placeholder, **`NAME`** (in synthetic demo: `student_id` only, no real names), **`Student ID#`**, **`Status:`** pill badge (`High` / `Moderate` / `Soft` / `Recovered` / `Learning baseline`).
- **Performance Chart Card:**
  - Dual-axis line chart over **`Week #`** (`01-week`–`10-week`): **`Days Absent`** (left axis) & **`GPA / Grade %`** (right axis), plus student's **own Weeks 1–4 baseline** reference.
  - Right-side toggle checkboxes: `GPA`, `Attendance`, `Teacher notes`.
  - Numbered/exclamation circle markers (`!`) on the combined timeline/graph where teacher notes were submitted; hovering displays a rounded speech-bubble preview above the `!` button (`teacher-notes-on-timeline-ux.mov`), and clicking opens the **Full View of Teacher Note** page.
- **History Table:**
  - Columns: **`Flag type`**, **`Date`** (Week), **`resolved?`** (`Y` / `N`) — preserves past flag history even after recovery.
- **Notes / Actions Card:**
  - Admin HITL controls (**Checked in**, **Dismiss with note**, **Snooze**) + **`+ Add Note`** button and note log.

## Administrator expanded view of teacher notes/forms submitted for students
![[Screenshot 2026-12-02 at 8.49.53 AM.png]]
- **Top Bar:** Logo (left), search bar, hamburger menu icon (right).
- **Header Row (3 cards):**
  - Left: **`teacher info`** (avatar, Teacher Name / ID #)
  - Center: **`DATE`** (`MM/DD/YYYY` or Week label)
  - Right: **`Reported student`** (Name / `Student ID#`, avatar, **`view`** button → returns to **Student Profile Page**)
- **Body Card:**
  - **`Button issues:`** pill tags showing the clicked observable-behavior buttons (and summed point value).
  - **`written notes:`** read-only text box showing the teacher's submitted note (`"Student has..."`).

## Teacher view of dashboard
![[Pasted image 20261202085050.png]]
- **Top Bar:** Logo (left), search bar (`Search by student name or student #`), hamburger menu icon (right).
- **Hero Banner:** `"Hi There!"` + short subtitle on the left; **`submit a form`** pill CTA button on the right (navigates to **Teacher Report View**).
- **Bottom Two-Column Grid:**
  - **Left — `FAQS` card:** `How flagging works →`, `What remains school's responsibility? →`, `Resource page →`, `How student data is protected →`
  - **Right — `messages` card:** filter icon + message preview rows.

## Teacher page to fill out concern form
![[Pasted image 20261202085130.png]]
- **Top Bar:** Logo (left), search bar, hamburger menu icon (right).
- **Student Selector Row:**
  - Circular **`click to Display Student image`** toggle (hidden by default for privacy unless clicked).
  - **`Student Name:`** searchable dropdown (in synthetic demo: `student_id` selector) that autofills **`Student #:`**.
- **`This student:` Quick-Select Buttons:**
  - Selectable pill/checkbox buttons for the observable behaviors (Low `1 pt`, Mid `2 pt`, High `5 pt` — see `00_BOB_CONTEXT.md` §4), showing live point sum.
- **`other notes:`** optional free-text box + **`Submit`** button (adds the report to `st.session_state` for the active week and immediately updates priority ranking).
# Style Guide
**Platform Name:** EduBaseline
**Main Logo:** [[ EduBaselineLogoArtboard 1.svg]]
**Logo Mark:** [[ EduBaselineLogoArtboard 2.svg]]
**Video References:** `video-references/site-main-page.mov`, `video-references/site-main-page-menu.mov`, `video-references/teacher-notes-on-timeline-ux.mov`
**Brand Colors (from video reference):**
- **Deep Navy:** `#0E234E` (dark sections, primary headings/ink, dark nav cards)
- **Sky Blue:** `#78B9F7` (gradient top, "by the numbers" background)
- **Soft Peach / Powder Petal:** `#FBE4D2` / `#FFE5D4` (gradient bottom, pill nav track, semi-circle arch, soft accents)
- **Crisp White:** `#FFFFFF` (active pill tabs, login/data cards, CTA buttons)
- **Functional Tier Accents:** Vibrant Coral `#ED6A5A` (High), Honey Bronze `#F4B860` (Moderate), Muted Teal `#87BBA2` (Normal / Recovered)
- **Gradients:** Sky-to-Peach `linear-gradient(180deg, #7AB8F5 0%, #C6DDF2 55%, #FBE4D2 100%)` and Peach-to-Sky `linear-gradient(180deg, #FBE4D2 0%, #C6DDF2 55%, #7AB8F5 100%)`
**Typography:** Monospace (`Space Mono`) for editorial headings, prompts, and `>` bullet points; bold sans (`DM Sans`) for emphasis; serif display (`Playfair Display`) for "by the numbers" stats.
**Animations & Motion:** CSS `@keyframes` fade-in-up on sections, staggered reveal for `>` bullet lines, gentle floating bounce on the hero `↓` button, sliding/elevated white pill tab indicator across `About` / `FAQs` / `Demo` in the peach nav track (`site-main-page-menu.mov`), and soft elevation/pill transitions on hover.
**4 Brand Defining Words:** Preventive, Connection, Personalized, Care
**Brand taglines:** "Data that starts a conversation" "built to measure students against themselves, not the crowd"