
import streamlit as st
import pandas as pd
from datetime import date, timedelta

from db import (
    init_db, get_subjects, add_subject, update_subject, delete_subject,
    get_topics, add_topic, update_topic, delete_topic,
    add_study_session, get_study_sessions, get_total_study_minutes
)

from engine import (
    recommendations, weighted_readiness, overall_readiness,
    days_left, rule_insights, means_ends_analysis,
    generate_daily_plan, revision_recommendations, study_summary
)


# =========================================================
# CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Stratify AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()


# =========================================================
# DESIGN SYSTEM
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    --ink:#202044;
    --muted:#777894;
    --purple:#7167E8;
    --purple2:#9A91FF;
    --line:#ECEBFA;
    --bg:#F7F7FD;
}

html, body, [class*="css"] {
    font-family:'DM Sans',sans-serif;
}

.stApp {
    background:radial-gradient(circle at 90% 0%,#EFEDFF 0,transparent 26%),var(--bg);
    color:var(--ink);
}

.block-container {
    max-width:1400px;
    padding-top:2rem;
    padding-bottom:3rem;
}

h1,h2,h3 {
    font-family:'Manrope',sans-serif!important;
    color:var(--ink)!important;
    letter-spacing:-.035em;
}

h1 {font-size:2.2rem!important;}
h2 {font-size:1.35rem!important;}
h3 {font-size:1.05rem!important;}

p,label,.stCaption {color:var(--muted);}

[data-testid="stSidebar"] {
    background:linear-gradient(180deg,#24234D 0%,#302B68 100%);
    border-right:0;
}

[data-testid="stSidebar"] * {color:#F6F5FF!important;}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background:rgba(255,255,255,.055);
    border:1px solid rgba(255,255,255,.06);
    padding:11px 14px;
    border-radius:12px;
    margin:4px 0;
    transition:.2s;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background:rgba(255,255,255,.13);
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background:linear-gradient(100deg,#7770EE,#9A83F7);
    border-color:transparent;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    font-weight:600;
    color:white!important;
}

[data-testid="stSidebar"] hr {
    border-color:rgba(255,255,255,.15);
}

.hero {
    position:relative;
    overflow:hidden;
    background:linear-gradient(112deg,#29265E 0%,#5146A4 58%,#8278F0 100%);
    padding:30px 34px;
    border-radius:24px;
    color:white;
    margin:2px 0 24px;
    box-shadow:0 16px 40px rgba(72,62,157,.18);
}

.hero:after {
    content:'✦';
    position:absolute;
    right:42px;
    top:-38px;
    font-size:190px;
    color:rgba(255,255,255,.08);
}

.hero .eyebrow {
    font-size:.72rem;
    font-weight:700;
    letter-spacing:.16em;
    text-transform:uppercase;
    color:#D8D4FF;
}

.hero h1 {
    color:white!important;
    font-size:2.25rem!important;
    margin:.35rem 0 .4rem!important;
    position:relative;
    z-index:1;
}

.hero p {
    color:#E7E4FF!important;
    margin:0;
    max-width:720px;
    position:relative;
    z-index:1;
    font-size:1rem;
}

.metric-card {
    background:rgba(255,255,255,.94);
    border:1px solid var(--line);
    border-radius:18px;
    padding:18px 19px;
    min-height:118px;
    box-shadow:0 7px 22px rgba(48,43,104,.035);
}

.metric-label {
    color:#85839F;
    font-size:.76rem;
    font-weight:700;
    letter-spacing:.08em;
    text-transform:uppercase;
}

.metric-value {
    font-family:'Manrope',sans-serif;
    color:var(--ink);
    font-size:1.9rem;
    font-weight:800;
    margin-top:7px;
    line-height:1.15;
}

.metric-note {
    color:#9694AA;
    font-size:.78rem;
    margin-top:5px;
}

.panel {
    background:white;
    border:1px solid var(--line);
    border-radius:18px;
    padding:19px 21px;
    box-shadow:0 7px 22px rgba(48,43,104,.035);
}

.rec-card {
    background:white;
    border:1px solid var(--line);
    border-left:4px solid #8075ED;
    border-radius:15px;
    padding:15px 18px;
    margin:10px 0;
    box-shadow:0 5px 16px rgba(48,43,104,.035);
}

.rec-card strong {color:#29265E;}

.small-muted {
    font-size:.82rem;
    color:#8987A1;
}

.pill {
    display:inline-block;
    padding:5px 10px;
    border-radius:999px;
    background:#F0EEFF;
    color:#6257C7;
    font-size:.72rem;
    font-weight:700;
}

div[data-testid="stProgressBar"]>div>div {
    background:linear-gradient(90deg,#7469E8,#A18AF6);
    border-radius:99px;
}

.stButton button,.stFormSubmitButton button {
    border-radius:11px!important;
    font-weight:700!important;
    min-height:2.55rem;
}

.stButton button[kind="primary"],
.stFormSubmitButton button[kind="primary"] {
    background:linear-gradient(100deg,#6F65E6,#9182F0);
    border:0;
    color:white;
}

[data-testid="stExpander"] {
    background:white;
    border:1px solid var(--line);
    border-radius:14px;
}

[data-testid="stMetric"] {
    background:#FAFAFF;
    border:1px solid var(--line);
    padding:12px 14px;
    border-radius:14px;
}

[data-testid="stMetricValue"] {color:#302B68;}

hr {border-color:var(--line);}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)


# =========================================================
# DATA
# =========================================================

subjects = [dict(s) for s in get_subjects()]
topics = [dict(t) for t in get_topics()]


# =========================================================
# REUSABLE UI FUNCTIONS
# =========================================================

def hero(title, subtitle, eyebrow="YOUR AI STUDY COMPANION"):
    st.markdown(
        f"""
        <div class="hero">
            <div class="eyebrow">{eyebrow}</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def metric(label, value, note, symbol="✦"):
    st.markdown(
        f"""
        <div class="metric-card">
            <div style="display:flex;justify-content:space-between">
                <div class="metric-label">{label}</div>
                <div style="font-size:1.15rem;color:#8278E8">{symbol}</div>
            </div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def empty_state(title, detail):
    st.info(f"✦ **{title}**\n\n{detail}")


def get_subject_topics(subject_id):
    return [
        t for t in topics
        if int(t["subject_id"]) == int(subject_id)
    ]


def get_subject_name(subject_id):
    for s in subjects:
        if int(s["id"]) == int(subject_id):
            return s["name"]
    return "Unknown subject"


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("""
    <div style='padding:12px 8px 22px'>
        <div style='font-size:2rem;font-weight:800;letter-spacing:-2px;color:white'>
            ✦ stratify<span style='color:#B8AEFF'>.</span>
        </div>
        <div style='font-size:.72rem;letter-spacing:.16em;color:#C6C2F3;font-weight:700'>
            AI STUDY COMPANION
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "<div style='font-size:.68rem;letter-spacing:.15em;font-weight:700;color:#AAA5E2;margin:5px 10px 10px'>YOUR WORKSPACE</div>",
        unsafe_allow_html=True
    )

    pages = [
        "Overview",
        "My Subjects",
        "Topic Tracker",
        "Study Strategy",
        "Daily Study Plan",
        "Revision Centre",
        "Study Analytics"
    ]

    icons = {
        "Overview": "◈   Overview",
        "My Subjects": "▦   My Subjects",
        "Topic Tracker": "◎   Topic Tracker",
        "Study Strategy": "✧   Study Strategy",
        "Daily Study Plan": "◷   Daily Study Plan",
        "Revision Centre": "↻   Revision Centre",
        "Study Analytics": "▥   Study Analytics"
    }

    page = st.radio(
        "Navigation",
        pages,
        label_visibility="collapsed",
        format_func=lambda x: icons[x]
    )

    st.markdown("<br><hr>", unsafe_allow_html=True)

    st.markdown("""
    <div style='padding:8px 10px'>
        <div style='font-weight:700;color:white'>Your progress, in focus.</div>
        <div style='font-size:.78rem;color:#C5C1E8;margin-top:5px'>
            A smarter way to plan, prepare and improve.
        </div>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# 1. OVERVIEW
# =========================================================

if page == "Overview":

    hero(
        "Make every study session count.",
        "Your preparation, priorities and progress — brought together in one clear view.",
        "WELCOME TO YOUR STUDY SPACE"
    )

    completed = sum(int(t["progress"]) == 100 for t in topics)

    readiness = overall_readiness(subjects, topics)

    next_exam = None
    upcoming = [
        s for s in subjects
        if days_left(s["exam_date"]) >= 0
    ]

    if upcoming:
        upcoming.sort(key=lambda s: s["exam_date"])
        next_exam = upcoming[0]

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric("Subjects", len(subjects), "Courses in your workspace", "▦")

    with c2:
        metric("Syllabus topics", len(topics), "Topics being tracked", "◎")

    with c3:
        metric("Completed", completed, "Topics fully finished", "✓")

    with c4:
        metric("Exam readiness", f"{readiness}%", "Importance-weighted mastery", "↗")

    st.write("")

    left, right = st.columns([1.25, .85], gap="large")

    with left:

        st.markdown("### Subject readiness")
        st.caption("Your preparation level across each course.")

        if subjects:

            for s in subjects:

                subtopics = get_subject_topics(s["id"])
                pct = weighted_readiness(subtopics)

                a, b = st.columns([4, 1])

                a.markdown(f"**{s['name']}**")
                a.caption(
                    f"{len(subtopics)} topics · "
                    f"{days_left(s['exam_date'])} days until exam"
                )

                b.markdown(
                    f"<div style='text-align:right;font-weight:800;color:#6E64D9;font-size:1.1rem'>{pct}%</div>",
                    unsafe_allow_html=True
                )

                st.progress(pct / 100)

        else:
            empty_state(
                "Your study space starts here",
                "Add a subject to see your preparation progress."
            )

    with right:

        st.markdown("### Next examination")

        if next_exam:

            days = days_left(next_exam["exam_date"])

            st.markdown(f"**{next_exam['name']}**")
            st.caption(f"Exam date: {next_exam['exam_date']}")

            st.markdown(
                f"<div style='font-family:Manrope;font-size:2.7rem;font-weight:800;color:#6F65E6;margin-top:13px'>{days}<span style='font-size:1rem;color:#8987A1'> days left</span></div>",
                unsafe_allow_html=True
            )

            st.progress(
                max(0, min(1, 1 - days / 60))
            )

        else:

            empty_state(
                "No upcoming exams",
                "Add an examination date to activate your countdown."
            )

    st.write("")

    st.markdown("### Your next best steps")

    recs = recommendations(topics, 3)

    if recs:

        for r in recs:

            st.markdown(f"**{r['name']}**")
            st.caption(
                f"{r['subject_name']} · "
                f"{r['progress']}% complete · "
                f"Priority {r['priority']}/100"
            )

            st.progress(r["priority"] / 100)
            st.write(r["reason"].capitalize() + ".")

            st.divider()

    else:

        st.success(
            "You're all caught up! Add topics or check your revision schedule."
        )

    if subjects and topics:

        with st.expander("View detailed preparation snapshot"):

            frame = pd.DataFrame([
                {
                    "Subject": s["name"],
                    "Readiness": weighted_readiness(
                        get_subject_topics(s["id"])
                    )
                }
                for s in subjects
            ])

            st.bar_chart(
                frame.set_index("Subject"),
                height=250
            )


# =========================================================
# 2. MY SUBJECTS
# =========================================================

elif page == "My Subjects":

    hero(
        "Build your study space.",
        "Manage your courses, examination dates and daily study availability.",
        "SUBJECT MANAGER"
    )

    add_col, list_col = st.columns([.9, 1.1], gap="large")

    with add_col:

        st.markdown("### Add a subject")

        with st.container(border=True):

            with st.form("subject_form", clear_on_submit=True):

                name = st.text_input(
                    "Subject name",
                    placeholder="e.g. Machine Learning"
                )

                exam = st.date_input(
                    "Exam date",
                    value=date.today() + timedelta(days=14),
                    min_value=date.today()
                )

                hours = st.number_input(
                    "Available study hours per day",
                    min_value=.5,
                    max_value=16.0,
                    value=2.0,
                    step=.5
                )

                submit = st.form_submit_button(
                    "＋ Add subject",
                    use_container_width=True,
                    type="primary"
                )

                if submit:

                    if name.strip():

                        try:
                            add_subject(name, exam, hours)
                            st.success("Subject added.")
                            st.rerun()

                        except ValueError as e:
                            st.error(str(e))

                    else:
                        st.error("Please enter a subject name.")

        st.caption(
            "Add your courses first, then divide their syllabi into topics."
        )

    with list_col:

        st.markdown(f"### Your subjects · {len(subjects)} added")

        if subjects:

            for s in subjects:

                subtopics = get_subject_topics(s["id"])
                pct = weighted_readiness(subtopics)

                with st.container(border=True):

                    st.markdown(f"**{s['name']}**")

                    st.caption(
                        f"Exam: {s['exam_date']} · "
                        f"{days_left(s['exam_date'])} days remaining · "
                        f"{s['daily_hours']} study hours/day"
                    )

                    st.progress(pct / 100)

                    st.caption(f"Readiness: {pct}%")

                    with st.expander("Edit subject details"):

                        with st.form(f"edit_subject_{s['id']}"):

                            new_name = st.text_input(
                                "Subject name",
                                value=s["name"]
                            )

                            new_exam = st.date_input(
                                "Exam date",
                                value=date.fromisoformat(s["exam_date"]),
                                min_value=date.today()
                            )

                            new_hours = st.number_input(
                                "Daily study hours",
                                min_value=.5,
                                max_value=16.0,
                                value=float(s["daily_hours"]),
                                step=.5
                            )

                            if st.form_submit_button(
                                "Save subject",
                                type="primary"
                            ):

                                try:
                                    update_subject(
                                        s["id"],
                                        new_name,
                                        new_exam,
                                        new_hours
                                    )

                                    st.success("Subject updated.")
                                    st.rerun()

                                except ValueError as e:
                                    st.error(str(e))

                    if st.button(
                        "Delete subject",
                        key=f"delete_subject_{s['id']}"
                    ):

                        delete_subject(s["id"])
                        st.rerun()

        else:

            empty_state(
                "No subjects yet",
                "Your courses will appear here once you add them."
            )


# =========================================================
# 3. TOPIC TRACKER
# =========================================================

elif page == "Topic Tracker":

    hero(
        "Turn your syllabus into progress.",
        "Track completion, difficulty, confidence and topic-level preparation.",
        "TOPIC TRACKER"
    )

    if not subjects:

        st.warning("Add a subject first.")

    else:

        labels = {
            s["id"]: s["name"]
            for s in subjects
        }

        sid = st.selectbox(
            "Choose a subject",
            list(labels),
            format_func=lambda x: labels[x]
        )

        current = get_subject_topics(sid)

        done = sum(int(t["progress"]) == 100 for t in current)

        avg = (
            round(
                sum(int(t["progress"]) for t in current)
                / len(current)
            )
            if current else 0
        )

        readiness = weighted_readiness(current)

        a, b, c = st.columns(3)

        with a:
            metric("Topics", len(current), "In this subject", "◎")

        with b:
            metric("Completed", done, "Fully finished", "✓")

        with c:
            metric("Readiness", f"{readiness}%", "Weighted mastery", "↗")

        st.write("")

        add_tab, manage_tab = st.tabs([
            "＋ Add a topic",
            "✎ Manage topics"
        ])

        with add_tab:

            with st.container(border=True):

                with st.form("topic_form", clear_on_submit=True):

                    name = st.text_input(
                        "Topic name",
                        placeholder="e.g. Gradient Descent"
                    )

                    c1, c2, c3 = st.columns(3)

                    importance = c1.slider(
                        "Exam importance", 1, 5, 4
                    )

                    difficulty = c2.slider(
                        "Difficulty", 1, 5, 3
                    )

                    confidence = c3.slider(
                        "Confidence", 1, 5, 2
                    )

                    progress = st.slider(
                        "Completion",
                        0, 100, 0, 10
                    )

                    add = st.form_submit_button(
                        "＋ Save topic",
                        use_container_width=True,
                        type="primary"
                    )

                    if add:

                        if name.strip():

                            try:
                                add_topic(
                                    sid,
                                    name,
                                    importance,
                                    difficulty,
                                    confidence,
                                    progress
                                )

                                st.success("Topic added.")
                                st.rerun()

                            except ValueError as e:
                                st.error(str(e))

                        else:
                            st.error("Please enter a topic name.")

        with manage_tab:

            if current:

                filter_choice = st.selectbox(
                    "Filter topics",
                    [
                        "All topics",
                        "Needs attention",
                        "In progress",
                        "Completed"
                    ]
                )

                filtered = [
                    t for t in current
                    if (
                        filter_choice == "All topics"
                        or (
                            filter_choice == "Needs attention"
                            and (
                                int(t["confidence"]) <= 2
                                or int(t["progress"]) < 40
                            )
                        )
                        or (
                            filter_choice == "In progress"
                            and 0 < int(t["progress"]) < 100
                        )
                        or (
                            filter_choice == "Completed"
                            and int(t["progress"]) == 100
                        )
                    )
                ]

                for t in filtered:

                    status = (
                        "Completed"
                        if t["progress"] == 100
                        else "Needs attention"
                        if t["confidence"] <= 2 or t["progress"] < 40
                        else "In progress"
                    )

                    with st.expander(
                        f"{t['name']} · {t['progress']}% · {status}"
                    ):

                        with st.form(f"edit_topic_{t['id']}"):

                            p = st.slider(
                                "Completion",
                                0, 100,
                                int(t["progress"]),
                                10
                            )

                            x, y, z = st.columns(3)

                            im = x.slider(
                                "Importance",
                                1, 5,
                                int(t["importance"])
                            )

                            df = y.slider(
                                "Difficulty",
                                1, 5,
                                int(t["difficulty"])
                            )

                            cf = z.slider(
                                "Confidence",
                                1, 5,
                                int(t["confidence"])
                            )

                            if st.form_submit_button(
                                "Save changes",
                                type="primary"
                            ):

                                try:
                                    update_topic(
                                        t["id"], p, im, df, cf
                                    )

                                    st.success("Topic updated.")
                                    st.rerun()

                                except ValueError as e:
                                    st.error(str(e))

                        if st.button(
                            "Delete topic",
                            key=f"delete_topic_{t['id']}"
                        ):

                            delete_topic(t["id"])
                            st.rerun()

                if not filtered:
                    st.info("No topics match this filter.")

            else:

                empty_state(
                    "No topics in this subject",
                    "Add your first topic using the Add a topic tab."
                )


# =========================================================
# 4. STUDY STRATEGY
# =========================================================

elif page == "Study Strategy":

    hero(
        "A plan with a reason behind it.",
        "Understand what to study next and why the AI recommends it.",
        "AI DECISION SUPPORT"
    )

    recs = recommendations(topics, 100)

    if not recs:

        empty_state(
            "Your strategy is taking shape",
            "Add subjects and topics to generate your personalised strategy."
        )

    else:

        st.markdown("### How Stratify makes decisions")

        st.markdown("""
        <div class="panel">
            <b>Explainable AI prioritisation</b>
            <div class="small-muted" style="margin-top:6px">
                Topics are ranked using examination urgency, importance,
                difficulty, confidence, completion and revision requirements.
                Higher priority indicates a stronger need for attention;
                it is not a prediction of examination results.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        subject_options = ["All subjects"] + sorted(
            set(r["subject_name"] for r in recs)
        )

        f1, f2 = st.columns([2, 1])

        selected = f1.selectbox(
            "Focus subject",
            subject_options
        )

        sort_mode = f2.selectbox(
            "Sort by",
            [
                "Highest priority",
                "Lowest completion",
                "Exam date"
            ]
        )

        visible = [
            r for r in recs
            if selected == "All subjects"
            or r["subject_name"] == selected
        ]

        if sort_mode == "Lowest completion":

            visible = sorted(
                visible,
                key=lambda r: r["progress"]
            )

        elif sort_mode == "Exam date":

            visible = sorted(
                visible,
                key=lambda r: r["exam_date"]
            )

        for i, r in enumerate(visible, 1):

            with st.container(border=True):

                x, y = st.columns([4, 1])

                x.markdown(f"**{i}. {r['name']}**")

                x.caption(
                    f"{r['subject_name']} · "
                    f"{r['progress']}% complete · "
                    f"{days_left(r['exam_date'])} days until exam"
                )

                y.metric(
                    "Priority",
                    f"{r['priority']}/100"
                )

                st.progress(r["priority"] / 100)

                st.write(r["reason"].capitalize() + ".")

                with st.expander(
                    "View AI reasoning and suggested actions"
                ):

                    st.markdown("**IF–THEN reasoning**")

                    for insight in rule_insights(
                        r, r["exam_date"]
                    ):

                        st.markdown(f"- {insight}")

                    st.markdown("**Means–ends analysis**")

                    actions = means_ends_analysis(r)

                    for action in actions:

                        st.markdown(
                            f"- **Gap:** {action['gap']}"
                        )

                        st.markdown(
                            f"  **Action:** {action['action']}"
                        )

                    st.caption(
                        f"Estimated topic mastery: {r['mastery']}% · "
                        f"Preparation gap: {r['gap']}%"
                    )


# =========================================================
# 5. DAILY STUDY PLAN
# =========================================================

elif page == "Daily Study Plan":

    hero(
        "Your study day, intelligently planned.",
        "Stratify selects tasks according to priority and your available time.",
        "PERSONALISED STUDY PLANNER"
    )

    if not subjects:

        st.warning("Add a subject before generating your study plan.")

    else:

        labels = {
            s["id"]: s["name"]
            for s in subjects
        }

        sid = st.selectbox(
            "Choose a subject for today's plan",
            list(labels),
            format_func=lambda x: labels[x]
        )

        selected_subject = next(
            s for s in subjects if s["id"] == sid
        )

        st.markdown(
            f"**Available daily study time:** "
            f"{selected_subject['daily_hours']} hours"
        )

        subtopics = get_subject_topics(sid)

        if not subtopics:

            st.info("Add topics to this subject to generate a study plan.")

        else:

            hours = st.number_input(
                "Study time available today (hours)",
                min_value=.5,
                max_value=16.0,
                value=float(selected_subject["daily_hours"]),
                step=.5
            )

            max_tasks = st.slider(
                "Maximum number of study tasks",
                1, 10, 5
            )

            if st.button(
                "✦ Generate my study plan",
                type="primary",
                use_container_width=True
            ):

                plan = generate_daily_plan(
                    subtopics,
                    hours,
                    max_tasks
                )

                st.session_state["daily_plan"] = plan
                st.session_state["daily_plan_subject"] = sid

            if (
                "daily_plan" in st.session_state
                and st.session_state.get("daily_plan_subject") == sid
            ):

                plan = st.session_state["daily_plan"]

                if plan:

                    total = sum(
                        p["duration_minutes"]
                        for p in plan
                    )

                    st.success(
                        f"Your plan is ready: {len(plan)} tasks · "
                        f"{total} minutes of focused study."
                    )

                    for i, task in enumerate(plan, 1):

                        with st.container(border=True):

                            a, b = st.columns([4, 1])

                            a.markdown(
                                f"**{i}. {task['name']}**"
                            )

                            a.caption(
                                f"{task['task_type']} · "
                                f"Priority {task['priority']}/100"
                            )

                            b.metric(
                                "Duration",
                                f"{task['duration_minutes']} min"
                            )

                            st.write(task["reason"].capitalize() + ".")

                            with st.expander("Suggested approach"):

                                st.write(
                                    "1. Review the relevant concepts."
                                )

                                st.write(
                                    "2. Study without distractions."
                                )

                                st.write(
                                    "3. Test yourself before moving on."
                                )

                    st.progress(
                        min(1.0, total / (hours * 60))
                    )

                else:

                    st.info(
                        "No pending tasks were found. "
                        "Check your revision centre or add more topics."
                    )


# =========================================================
# 6. REVISION CENTRE
# =========================================================

elif page == "Revision Centre":

    hero(
        "Remember what you learn.",
        "Keep your knowledge fresh with confidence-based spaced revision.",
        "SMART REVISION CENTRE"
    )

    revision_list = revision_recommendations(topics)

    due_topics = [
        t for t in topics
        if t.get("next_revision_date")
        and t["next_revision_date"] <= date.today().isoformat()
    ]

    st.markdown("### Revision overview")

    a, b, c = st.columns(3)

    with a:
        metric(
            "Revision candidates",
            len(revision_list),
            "Topics needing reinforcement",
            "↻"
        )

    with b:
        metric(
            "Scheduled and overdue",
            len(due_topics),
            "Revision dates reached",
            "◷"
        )

    with c:
        total_revisions = sum(
            int(t.get("revision_count") or 0)
            for t in topics
        )

        metric(
            "Revisions completed",
            total_revisions,
            "Recorded revision sessions",
            "✓"
        )

    st.write("")

    if revision_list:

        st.markdown("### Topics to revise")

        for t in revision_list:

            with st.container(border=True):

                st.markdown(f"**{t['name']}**")

                st.caption(
                    f"{t['subject_name']} · "
                    f"Confidence: {t['confidence']}/5 · "
                    f"Completion: {t['progress']}%"
                )

                st.info(
                    t.get(
                        "revision_reason",
                        "This topic may benefit from reinforcement."
                    )
                )

                with st.form(f"revision_form_{t['id']}"):

                    duration = st.number_input(
                        "Revision duration (minutes)",
                        min_value=5,
                        max_value=240,
                        value=30,
                        step=5
                    )

                    confidence_after = st.slider(
                        "Confidence after revision",
                        1, 5,
                        int(t["confidence"])
                    )

                    notes = st.text_input(
                        "Revision notes (optional)"
                    )

                    submit = st.form_submit_button(
                        "✓ Record revision",
                        type="primary"
                    )

                    if submit:

                        try:

                            next_date = add_study_session(
                                t["id"],
                                duration,
                                session_type="revision",
                                confidence_after=confidence_after,
                                notes=notes
                            )

                            st.success(
                                f"Revision recorded! "
                                f"Next revision: {next_date}"
                            )

                            st.rerun()

                        except ValueError as e:
                            st.error(str(e))

    else:

        st.success(
            "No revision candidates at the moment. "
            "Keep tracking your confidence and revision dates."
        )

    st.write("")

    with st.expander("How spaced revision works"):

        st.markdown("""
        Stratify uses a simple confidence-based revision interval:

        | Confidence | Next revision |
        |---|---:|
        | 1/5 | 1 day |
        | 2/5 | 2 days |
        | 3/5 | 4 days |
        | 4/5 | 7 days |
        | 5/5 | 14 days |

        Lower confidence results in an earlier revision.
        These are prototype scheduling rules, not a clinically
        or scientifically calibrated memory model.
        """)


# =========================================================
# 7. STUDY ANALYTICS
# =========================================================

elif page == "Study Analytics":

    hero(
        "Measure your preparation.",
        "Understand your study habits, time investment and progress.",
        "STUDY PERFORMANCE ANALYTICS"
    )

    sessions = [
        dict(s) for s in get_study_sessions()
    ]

    summary = study_summary(sessions)

    total_minutes = get_total_study_minutes()

    a, b, c, d = st.columns(4)

    with a:
        metric(
            "Study hours",
            summary["total_hours"],
            "Total recorded time",
            "◷"
        )

    with b:
        metric(
            "Sessions",
            summary["session_count"],
            "Recorded study sessions",
            "▤"
        )

    with c:
        metric(
            "Average session",
            f"{summary['average_session_minutes']} min",
            "Average session duration",
            "◴"
        )

    with d:
        metric(
            "Readiness",
            f"{overall_readiness(subjects, topics)}%",
            "Current exam readiness",
            "↗"
        )

    st.write("")

    if sessions:

        st.markdown("### Your study history")

        session_frame = pd.DataFrame(sessions)

        session_frame["studied_on"] = pd.to_datetime(
            session_frame["studied_on"]
        )

        daily = (
            session_frame
            .groupby("studied_on")["duration_minutes"]
            .sum()
            .reset_index()
        )

        daily["Study hours"] = (
            daily["duration_minutes"] / 60
        )

        st.markdown("#### Daily study time")

        st.line_chart(
            daily.set_index("studied_on")["Study hours"],
            height=280
        )

        st.markdown("#### Study activity by session type")

        type_summary = (
            session_frame
            .groupby("session_type")["duration_minutes"]
            .sum()
        )

        st.bar_chart(
            type_summary,
            height=220
        )

        st.markdown("#### Recent sessions")

        display = session_frame[
            [
                "studied_on",
                "subject_name",
                "topic_name",
                "session_type",
                "duration_minutes"
            ]
        ].copy()

        display.columns = [
            "Date",
            "Subject",
            "Topic",
            "Session type",
            "Duration (minutes)"
        ]

        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True
        )

    else:

        empty_state(
            "No study sessions recorded yet",
            "Record your first study or revision session to activate analytics."
        )

    st.write("")

    with st.expander("Record a study session"):

        if not topics:

            st.info("Add topics before recording study sessions.")

        else:

            topic_options = {
                t["id"]: (
                    f"{t['subject_name']} — {t['name']}"
                )
                for t in topics
            }

            with st.form("manual_session_form"):

                selected_topic = st.selectbox(
                    "Choose topic",
                    list(topic_options),
                    format_func=lambda x: topic_options[x]
                )

                session_type = st.selectbox(
                    "Session type",
                    ["study", "practice", "revision"]
                )

                duration = st.number_input(
                    "Duration (minutes)",
                    min_value=5,
                    max_value=480,
                    value=30,
                    step=5
                )

                confidence_after = st.slider(
                    "Confidence after session",
                    1, 5, 3
                )

                notes = st.text_area(
                    "What did you study? (optional)"
                )

                save = st.form_submit_button(
                    "Save study session",
                    type="primary",
                    use_container_width=True
                )

                if save:

                    try:

                        add_study_session(
                            selected_topic,
                            duration,
                            session_type,
                            confidence_after,
                            notes
                        )

                        st.success("Study session recorded.")
                        st.rerun()

                    except ValueError as e:
                        st.error(str(e))


# =========================================================
# END OF STRATIFY AI
# =========================================================
