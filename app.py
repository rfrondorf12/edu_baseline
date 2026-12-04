"""
app.py — EduBaseline Streamlit Dashboard
Multi-view app using st.session_state.page routing.
"""

import streamlit as st
import pandas as pd
import engine

# ── Palette ──────────────────────────────────────────────────────────────────
C_CHARCOAL   = "#4E5166"
C_CORAL      = "#ED6A5A"   # High
C_PETAL      = "#FFE5D4"   # soft bg
C_TEAL       = "#87BBA2"   # Normal / Recovered
C_HONEY      = "#F4B860"   # Moderate
C_WHITE      = "#FFFFFF"

TIER_COLOR = {"High": C_CORAL, "Moderate": C_HONEY, "Soft": C_PETAL,
              "Recovered": C_TEAL, "Learning baseline": C_TEAL, "Normal": C_TEAL}

WEEKS = [f"{i:02d}-week" for i in range(1, 11)]

# ── Observable-behavior buttons ───────────────────────────────────────────────
LOW_BUTTONS  = engine.LOW_BUTTONS
MID_BUTTONS  = engine.MID_BUTTONS
HIGH_BUTTONS = engine.HIGH_BUTTONS
BUTTON_POINTS = engine.BUTTON_POINTS

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="EduBaseline", page_icon="📊", layout="wide")

# ── Inject brand CSS ──────────────────────────────────────────────────────────
st.markdown(f"""
<style>
  body, .stApp {{ background: {C_PETAL}; font-family: 'Segoe UI', sans-serif; }}
  .edu-brand {{ color: {C_CHARCOAL}; font-weight: 800; font-size: 1.5rem; }}
  .demo-badge {{
    background: {C_CORAL}; color: #fff; padding: 2px 10px;
    border-radius: 20px; font-size: 0.75rem; font-weight: 700;
    display: inline-block; margin-bottom: 4px;
  }}
  .tier-pill {{
    display: inline-block; padding: 2px 10px; border-radius: 20px;
    font-size: 0.8rem; font-weight: 700; color: #fff;
  }}
  .pill-High      {{ background: {C_CORAL}; }}
  .pill-Moderate  {{ background: {C_HONEY}; color: #333; }}
  .pill-Soft      {{ background: {C_CHARCOAL}; }}
  .pill-Recovered {{ background: {C_TEAL}; }}
  .pill-Normal    {{ background: {C_TEAL}; }}
  h1,h2,h3 {{ color: {C_CHARCOAL}; }}
  .stButton>button {{
    border-radius: 24px; background: {C_CHARCOAL}; color: #fff;
    border: none; font-weight: 600;
  }}
  .stButton>button:hover {{ background: {C_CORAL}; }}
</style>
""", unsafe_allow_html=True)

# ── Session state defaults ─────────────────────────────────────────────────────
def _init():
    defaults = dict(
        page="main", role=None, current_week="10-week",
        viewed_student=None, viewed_note=None,
        admin_notes={},   # {student_id: [{"action":..,"note":..,"week":..}]}
        extra_reports=[],  # live teacher reports [{student_id, report_value, report_buttons, week, notes}]
        dismissed={},     # {student_id: True}
        snoozed={},
    )
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init()

# ── Data ───────────────────────────────────────────────────────────────────────
@st.cache_data
def load_df():
    return engine.load_data()

df = load_df()

# ── Helpers ───────────────────────────────────────────────────────────────────
def go(page, **kwargs):
    st.session_state.page = page
    for k, v in kwargs.items():
        st.session_state[k] = v
    st.rerun()

def demo_badge():
    st.markdown('<span class="demo-badge">⚠ Synthetic demo data</span>', unsafe_allow_html=True)

def tier_pill(tier):
    cls = f"pill-{tier}" if tier else "pill-Normal"
    label = tier or "Normal"
    return f'<span class="tier-pill {cls}">{label}</span>'

def top_bar(show_search=False):
    col1, col2, col3 = st.columns([2, 5, 1])
    with col1:
        st.markdown('<span class="edu-brand">EduBaseline</span>', unsafe_allow_html=True)
    with col2:
        if show_search:
            q = st.text_input("", placeholder="Search by student #", label_visibility="collapsed", key="search_bar")
            if q:
                st.session_state.viewed_student = q.strip()
                go("student_profile")
    with col3:
        if st.session_state.role:
            if st.button("☰ Log Out", key="logout_btn"):
                st.session_state.role = None
                go("main")

def get_flagged(week=None):
    wk = week or st.session_state.current_week
    flagged, recovered, details = engine.evaluate_cohort(
        df, wk, extra_reports=st.session_state.extra_reports
    )
    return flagged, recovered, details

# ── PAGES ─────────────────────────────────────────────────────────────────────

def page_main():
    top_bar()
    demo_badge()
    st.markdown("---")

    # Hero
    st.markdown(f"<h1 style='color:{C_CHARCOAL};font-size:2.4rem'>Welcome</h1>", unsafe_allow_html=True)
    st.markdown("*Data that starts a conversation.*  \n*Built to measure students against themselves, not the crowd.*")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🏛  I am an administrator →", use_container_width=True):
            go("admin_login")
    with c2:
        if st.button("👩‍🏫  I am a teacher →", use_container_width=True):
            go("teacher_login")

    st.markdown("---")

    # What is this
    with st.expander("📌 What is this?"):
        st.write(
            "EduBaseline is an early check-in monitoring tool. "
            "It measures each student against **their own** Weeks 1–4 baseline—"
            "never against the class average—and surfaces students who may need a conversation. "
            "No diagnoses. No automated outreach. Human-in-the-loop only."
        )

    # By the numbers
    st.markdown("### By the numbers")
    n1, n2, n3 = st.columns(3)
    flagged_10, recovered_10, _ = get_flagged("10-week")
    with n1: st.metric("Students in demo cohort", 40)
    with n2: st.metric("Flagged at Week 10", len(flagged_10))
    with n3: st.metric("Recovered at Week 10", len(recovered_10))

    n4, n5, n6 = st.columns(3)
    high_ct = sum(1 for r in flagged_10 if r["tier"] == "High")
    mod_ct  = sum(1 for r in flagged_10 if r["tier"] == "Moderate")
    soft_ct = sum(1 for r in flagged_10 if r["tier"] == "Soft")
    with n4: st.metric("High Check-In Priority", high_ct)
    with n5: st.metric("Moderate", mod_ct)
    with n6: st.metric("Soft / Watch", soft_ct)

    st.markdown("---")
    with st.expander("❓ FAQs"):
        st.write("**How does flagging work?** Each student is compared to their own first-4-week baseline.")
        st.write("**What stays school's responsibility?** All follow-up contact and support decisions.")
        st.write("**How is student data protected?** Only pseudonymous IDs are shown — no real names.")

    st.markdown(
        f"<div style='margin-top:2rem;color:{C_CHARCOAL};font-size:0.8rem'>"
        "made by: EduBaseline &nbsp;|&nbsp; contact: demo@edubaseline.app"
        "</div>", unsafe_allow_html=True
    )


def page_admin_login():
    top_bar()
    demo_badge()
    st.markdown("---")
    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.markdown(f"<h2>Administrator Log In</h2><p style='color:gray'>Sign in to your admin dashboard.</p>", unsafe_allow_html=True)
        st.text_input("Email or Admin ID", key="admin_email")
        st.text_input("Password", type="password", key="admin_pw")
        rc, lc = st.columns(2)
        with rc: st.checkbox("Remember me")
        with lc: st.markdown("<a href='#'>Forgot password?</a>", unsafe_allow_html=True)
        if st.button("Log In →", use_container_width=True, key="admin_login_btn"):
            st.session_state.role = "admin"
            go("admin_home")
        st.markdown("Teacher? **[Log in here →](#)**", unsafe_allow_html=True)
        if st.button("Switch to Teacher Login", key="switch_to_teacher"):
            go("teacher_login")


def page_teacher_login():
    top_bar()
    demo_badge()
    st.markdown("---")
    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.markdown("<h2>Teacher Log In</h2><p style='color:gray'>Sign in to submit check-in reports.</p>", unsafe_allow_html=True)
        st.text_input("Email or Teacher ID", key="teacher_email")
        st.text_input("Password", type="password", key="teacher_pw")
        rc, lc = st.columns(2)
        with rc: st.checkbox("Remember me", key="teacher_rem")
        with lc: st.markdown("<a href='#'>Forgot password?</a>", unsafe_allow_html=True)
        if st.button("Log In →", use_container_width=True, key="teacher_login_btn"):
            st.session_state.role = "teacher"
            go("teacher_dashboard")
        st.markdown("Administrator? **[Log in here →](#)**", unsafe_allow_html=True)
        if st.button("Switch to Admin Login", key="switch_to_admin"):
            go("admin_login")


def page_admin_home():
    top_bar(show_search=True)
    demo_badge()
    st.markdown("---")

    # Week scrubber
    week_idx = WEEKS.index(st.session_state.current_week)
    chosen = st.select_slider("Week Scrubber", options=WEEKS, value=WEEKS[week_idx], key="week_scrubber_home")
    if chosen != st.session_state.current_week:
        st.session_state.current_week = chosen
        st.rerun()

    flagged, recovered, details = get_flagged()
    total = len(df["student_id"].unique())
    pct = round(len(flagged) / total * 100) if total else 0

    # Summary banner
    st.markdown(f"""
    <div style='background:{C_CHARCOAL};color:#fff;padding:1.2rem 2rem;border-radius:12px;display:flex;align-items:center;gap:2rem'>
      <div style='font-size:2.5rem;font-weight:900'>{pct}%</div>
      <div>
        <div style='font-size:1rem;font-weight:600'>Percent of students ID'd as struggling</div>
        <div style='font-size:0.8rem;opacity:.8'>{len(flagged)} of {total} students flagged at {st.session_state.current_week}</div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("view flags →", key="view_flags_btn"):
        go("admin_flags")

    st.markdown("---")

    # Menu drawer (expander)
    with st.expander("☰ Menu"):
        st.markdown("**FLAGS**")
        if st.button("> High / Urgent", key="mf_high"):
            st.session_state["flag_filter_tier"] = ["High"]
            go("admin_flags")
        if st.button("> Moderate", key="mf_mod"):
            st.session_state["flag_filter_tier"] = ["Moderate"]
            go("admin_flags")
        if st.button("> Watch (Soft)", key="mf_soft"):
            st.session_state["flag_filter_tier"] = ["Soft"]
            go("admin_flags")
        if st.button("> w/ Teacher Note", key="mf_note"):
            st.session_state["flag_filter_note"] = True
            go("admin_flags")
        st.markdown("**RESOURCES**")
        st.write("→ Helplines | → Studies")
        st.markdown("**ABOUT**")
        st.write("→ How it works | → Who made it | → FAQs")
        st.markdown("**MESSAGES**")
        st.write("→ w/ Teachers | → w/ Parents *(manual only)*")

    # Bottom grid
    col_l, col_r = st.columns(2)
    with col_l:
        st.markdown("### FAQs")
        st.markdown("- [How flagging works →](#)")
        st.markdown("- [What remains school's responsibility? →](#)")
        st.markdown("- [Resource page →](#)")
        st.markdown("- [How student data is protected →](#)")
    with col_r:
        st.button("resources →", key="res_btn")
        st.markdown("### Messages")
        st.info("No new messages. *(Staff-to-staff only — no automated student/parent contact.)*")


def page_admin_flags():
    top_bar(show_search=True)
    demo_badge()
    st.markdown("---")

    week_idx = WEEKS.index(st.session_state.current_week)
    chosen = st.select_slider("Week Scrubber", options=WEEKS, value=WEEKS[week_idx], key="week_scrubber_flags")
    if chosen != st.session_state.current_week:
        st.session_state.current_week = chosen
        st.rerun()

    flagged, recovered, details = get_flagged()

    # Sidebar filters
    with st.sidebar:
        st.markdown("### Filter Flags")
        tier_opts = st.multiselect("Flag Types", ["High", "Moderate", "Soft", "Support Floor"],
                                   default=st.session_state.get("flag_filter_tier", ["High", "Moderate", "Soft"]))
        only_note = st.checkbox("Has teacher note", value=st.session_state.get("flag_filter_note", False))
        show_resolved = st.checkbox("Show resolved / recovered")
        # clear stored filter overrides after applying
        st.session_state["flag_filter_tier"] = tier_opts
        st.session_state["flag_filter_note"] = only_note

    rows = list(flagged)
    if show_resolved:
        rows += recovered

    # Apply filters
    def row_match(r):
        tier = r.get("tier") or r.get("status")
        sf = r.get("support_floor", False)
        tier_ok = (
            (tier in tier_opts) or
            (sf and "Support Floor" in tier_opts)
        )
        note_ok = (not only_note) or (r.get("active_report_value", 0) >= 1)
        return tier_ok and note_ok

    rows = [r for r in rows if row_match(r)]

    if not rows:
        st.info("No flags match the current filters.")
        return

    st.markdown(f"### Check-In Priority Flags — {st.session_state.current_week}")
    for r in rows:
        sid = r["student_id"]
        tier = r.get("tier") or r.get("status", "")
        reason_text = r["reasons"][0] if r["reasons"] else "—"
        has_note = "✓" if r.get("active_report_value", 0) >= 1 else ""
        col1, col2, col3, col4 = st.columns([2, 5, 1, 1])
        with col1:
            st.write(sid)
        with col2:
            st.markdown(f"{tier_pill(tier)} {reason_text}", unsafe_allow_html=True)
        with col3:
            st.write(has_note)
        with col4:
            if st.button("view →", key=f"view_{sid}"):
                go("student_profile", viewed_student=sid)


def page_student_profile():
    top_bar(show_search=True)
    demo_badge()
    st.markdown("---")

    week_idx = WEEKS.index(st.session_state.current_week)
    chosen = st.select_slider("Week Scrubber", options=WEEKS, value=WEEKS[week_idx], key="week_scrubber_prof")
    if chosen != st.session_state.current_week:
        st.session_state.current_week = chosen
        st.rerun()

    sid = st.session_state.get("viewed_student")
    if not sid or sid not in df["student_id"].values:
        st.warning("No student selected.")
        if st.button("← Back to Flags"):
            go("admin_flags")
        return

    _, _, details = get_flagged()
    r = details.get(sid, {})
    tier = r.get("tier") or r.get("status", "Normal")
    status_label = r.get("status", "Normal")
    baseline_grade = r.get("baseline_grade")
    baseline_absent = r.get("baseline_absent")

    # Header
    st.markdown(f"## {sid}")
    st.markdown(f"**Status:** {tier_pill(tier)}", unsafe_allow_html=True)
    if r.get("reasons"):
        for reason in r["reasons"]:
            st.write(f"- {reason}")

    if st.button("← Back to Flags"):
        go("admin_flags")

    st.markdown("---")

    # Performance chart
    st.markdown("### Performance Chart")
    srows = df[df["student_id"] == sid].sort_values("week_int")
    w_int = int(st.session_state.current_week.split("-")[0])
    srows = srows[srows["week_int"] <= w_int]

    show_gpa  = st.checkbox("GPA", value=True, key="chk_gpa")
    show_att  = st.checkbox("Attendance (Days Absent)", value=True, key="chk_att")
    show_notes = st.checkbox("Teacher Notes", value=True, key="chk_notes")

    chart_data = pd.DataFrame({"Week": srows["week"].tolist()})
    if show_gpa:
        chart_data["Grade %"] = srows["grade"].tolist()
        if baseline_grade:
            chart_data["Grade Baseline"] = [baseline_grade] * len(srows)
    if show_att:
        chart_data["Days Absent"] = srows["days_absent"].tolist()
        if baseline_absent is not None:
            chart_data["Absent Baseline"] = [baseline_absent] * len(srows)
    chart_data = chart_data.set_index("Week")
    st.line_chart(chart_data)

    # Teacher note markers
    if show_notes:
        note_rows = srows[srows["teacher_report"] == 1]
        if not note_rows.empty:
            st.markdown("**Teacher note markers (click to view):**")
            for i, (_, nrow) in enumerate(note_rows.iterrows(), 1):
                note_wk = nrow["week"]
                note_btns = nrow["report_buttons"]
                note_pts = nrow["report_value"]
                lbl = f"① Note #{i} — {note_wk} ({note_btns}, {note_pts} pts)" if note_btns else f"Note #{i} — {note_wk} ({note_pts} pts)"
                if st.button(lbl, key=f"note_btn_{sid}_{i}"):
                    go("teacher_note_detail", viewed_note={
                        "student_id": sid, "week": note_wk,
                        "report_buttons": note_btns, "report_value": note_pts,
                        "written_notes": ""
                    })

    st.markdown("---")

    # History table
    st.markdown("### Flag History")
    hist = r.get("flag_history", [])
    if hist:
        hist_df = pd.DataFrame(hist)[["tier", "week", "resolved"]]
        hist_df.columns = ["Flag type", "Week", "Resolved?"]
        hist_df["Resolved?"] = hist_df["Resolved?"].map({True: "Y", False: "N"})
        st.dataframe(hist_df, use_container_width=True, hide_index=True)
    else:
        st.write("No prior flag history.")

    st.markdown("---")

    # HITL Notes / Actions
    st.markdown("### Notes / Actions")
    admin_notes = st.session_state.admin_notes.setdefault(sid, [])

    act_col1, act_col2, act_col3 = st.columns(3)
    with act_col1:
        if st.button("✅ Checked in", key=f"checkin_{sid}"):
            admin_notes.append({"action": "Checked in", "note": "", "week": st.session_state.current_week})
            st.success("Marked as checked in.")
    with act_col2:
        dismiss_note = st.text_input("Dismiss note", key=f"dismiss_note_{sid}", placeholder="Optional note...")
        if st.button("🗑 Dismiss with note", key=f"dismiss_{sid}"):
            admin_notes.append({"action": "Dismissed", "note": dismiss_note, "week": st.session_state.current_week})
            st.session_state.dismissed[sid] = True
            st.success("Dismissed.")
    with act_col3:
        if st.button("⏸ Snooze", key=f"snooze_{sid}"):
            admin_notes.append({"action": "Snoozed", "note": "", "week": st.session_state.current_week})
            st.session_state.snoozed[sid] = True
            st.info("Snoozed.")

    add_note = st.text_area("+ Add Note", key=f"add_note_{sid}", placeholder="Type a note...")
    if st.button("Save Note", key=f"save_note_{sid}"):
        if add_note.strip():
            admin_notes.append({"action": "Note", "note": add_note, "week": st.session_state.current_week})
            st.success("Note saved.")

    if admin_notes:
        st.markdown("**Action log:**")
        for entry in admin_notes:
            st.write(f"- [{entry['week']}] **{entry['action']}** {entry['note']}")


def page_teacher_note_detail():
    top_bar(show_search=True)
    demo_badge()
    st.markdown("---")

    note = st.session_state.get("viewed_note", {})
    if not note:
        st.warning("No note selected.")
        if st.button("← Back"):
            go("student_profile")
        return

    # Header row: teacher info | date | reported student
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("### Teacher Info")
        st.write("👤 Teacher (Demo)")
        st.write("ID: TCHR-DEMO")
    with c2:
        st.markdown("### Date / Week")
        st.write(note.get("week", "—"))
    with c3:
        st.markdown("### Reported Student")
        st.write(note.get("student_id", "—"))
        if st.button("view student →", key="view_from_note"):
            go("student_profile", viewed_student=note.get("student_id"))

    st.markdown("---")

    # Button issues
    st.markdown("### Button issues:")
    btns_raw = note.get("report_buttons", "")
    pts = note.get("report_value", 0)
    if btns_raw:
        for b in btns_raw.split(";"):
            b = b.strip()
            if b:
                bpts = BUTTON_POINTS.get(b, 0)
                color = C_CORAL if bpts >= 5 else (C_HONEY if bpts == 2 else C_CHARCOAL)
                st.markdown(
                    f'<span style="background:{color};color:#fff;padding:3px 10px;border-radius:12px;margin:2px;display:inline-block">{b} ({bpts} pts)</span>',
                    unsafe_allow_html=True
                )
    st.write(f"**Total points: {pts}**")

    # Written notes
    st.markdown("### Written notes:")
    written = note.get("written_notes", "")
    st.text_area("", value=written if written else "(none)", disabled=True, key="written_notes_view")

    if st.button("← Back to Student Profile"):
        go("student_profile")


def page_teacher_dashboard():
    top_bar(show_search=False)
    demo_badge()
    st.markdown("---")

    # Hero banner
    hc1, hc2 = st.columns([3, 1])
    with hc1:
        st.markdown(f"<h2 style='color:{C_CHARCOAL}'>Hi There! 👋</h2>", unsafe_allow_html=True)
        st.write("Submit a quick check-in report for any student who might need extra support.")
    with hc2:
        if st.button("submit a form →", use_container_width=True, key="submit_form_cta"):
            go("teacher_report_form")

    st.markdown("---")

    # Week scrubber (read-only context for teachers)
    week_idx = WEEKS.index(st.session_state.current_week)
    chosen = st.select_slider("Week Scrubber", options=WEEKS, value=WEEKS[week_idx], key="week_scrubber_teacher")
    if chosen != st.session_state.current_week:
        st.session_state.current_week = chosen
        st.rerun()

    # Bottom grid
    col_l, col_r = st.columns(2)
    with col_l:
        st.markdown("### FAQs")
        with st.expander("How flagging works →"):
            st.write("Students are compared to their own first-4-week baseline, not the class average.")
        with st.expander("What remains school's responsibility? →"):
            st.write("All follow-up contact, support decisions, and parent communication stay with school staff.")
        with st.expander("Resource page →"):
            st.write("See your school counselor resources page.")
        with st.expander("How student data is protected →"):
            st.write("Only pseudonymous IDs are used. No real names are stored or displayed.")
    with col_r:
        st.markdown("### Messages")
        st.info("No new messages. *(Staff-to-staff only)*")


def page_teacher_report_form():
    top_bar(show_search=False)
    demo_badge()
    st.markdown("---")

    week_idx = WEEKS.index(st.session_state.current_week)
    chosen = st.select_slider("Week Scrubber", options=WEEKS, value=WEEKS[week_idx], key="week_scrubber_form")
    if chosen != st.session_state.current_week:
        st.session_state.current_week = chosen
        st.rerun()

    st.markdown("## Submit a Check-In Report")

    # Student selector
    all_students = sorted(df["student_id"].unique().tolist())
    sel_student = st.selectbox("Student #:", all_students, key="report_student_sel")
    st.write(f"Student ID: **{sel_student}**")

    st.markdown("---")
    st.markdown("### This student:")

    # Observable behavior buttons — using session state toggles
    selected_buttons = []

    st.markdown("**Low — 1 pt each:**")
    low_cols = st.columns(len(LOW_BUTTONS))
    for i, btn in enumerate(LOW_BUTTONS):
        key = f"lb_{i}"
        if key not in st.session_state:
            st.session_state[key] = False
        with low_cols[i]:
            if st.checkbox(btn, key=key):
                selected_buttons.append(btn)

    st.markdown("**Mid — 2 pts each:**")
    mid_cols = st.columns(len(MID_BUTTONS))
    for i, btn in enumerate(MID_BUTTONS):
        key = f"mb_{i}"
        if key not in st.session_state:
            st.session_state[key] = False
        with mid_cols[i]:
            if st.checkbox(btn, key=key):
                selected_buttons.append(btn)

    st.markdown("**High — 5 pts each (auto-High):**")
    high_cols = st.columns(len(HIGH_BUTTONS))
    for i, btn in enumerate(HIGH_BUTTONS):
        key = f"hb_{i}"
        if key not in st.session_state:
            st.session_state[key] = False
        with high_cols[i]:
            if st.checkbox(btn, key=key):
                selected_buttons.append(btn)

    # Live score
    live_score = sum(BUTTON_POINTS.get(b, 0) for b in selected_buttons)
    st.markdown(f"**Live point total: {live_score}**")

    other_notes = st.text_area("other notes:", key="report_other_notes", placeholder="Optional free-text note...")

    if st.button("Submit →", key="submit_report_btn"):
        report = {
            "student_id": sel_student,
            "week": st.session_state.current_week,
            "report_value": live_score if live_score > 0 else 1,
            "report_buttons": ";".join(selected_buttons),
            "written_notes": other_notes,
            "teacher_report": 1,
        }
        st.session_state.extra_reports.append(report)
        # Clear checkboxes
        for i in range(len(LOW_BUTTONS)):  st.session_state[f"lb_{i}"] = False
        for i in range(len(MID_BUTTONS)):  st.session_state[f"mb_{i}"] = False
        for i in range(len(HIGH_BUTTONS)): st.session_state[f"hb_{i}"] = False
        st.success(f"Report submitted for {sel_student} — ranking updated.")
        st.rerun()

    if st.button("← Back to Dashboard", key="back_to_dash"):
        go("teacher_dashboard")


# ── Router ────────────────────────────────────────────────────────────────────
PAGE_MAP = {
    "main":                page_main,
    "admin_login":         page_admin_login,
    "teacher_login":       page_teacher_login,
    "admin_home":          page_admin_home,
    "admin_flags":         page_admin_flags,
    "student_profile":     page_student_profile,
    "teacher_note_detail": page_teacher_note_detail,
    "teacher_dashboard":   page_teacher_dashboard,
    "teacher_report_form": page_teacher_report_form,
}

# Role guard
ADMIN_PAGES   = {"admin_login", "admin_home", "admin_flags", "student_profile", "teacher_note_detail"}
TEACHER_PAGES = {"teacher_login", "teacher_dashboard", "teacher_report_form"}

page = st.session_state.page
role = st.session_state.role

if role == "admin" and page in TEACHER_PAGES:
    st.session_state.page = "admin_home"
    st.rerun()
elif role == "teacher" and page in ADMIN_PAGES:
    st.session_state.page = "teacher_dashboard"
    st.rerun()

PAGE_MAP.get(page, page_main)()
