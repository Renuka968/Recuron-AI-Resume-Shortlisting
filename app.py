from __future__ import annotations

import pandas as pd
import streamlit as st

from job_config import DEFAULT_JOB, JobProfile, parse_skill_list
from resume_parser import Candidate, parse_resume, rank_candidates

st.set_page_config(
    page_title="Candidate Atlas",
    page_icon=":material/groups:",
    layout="wide",
)


def demo_candidates() -> list[Candidate]:
    """Synthetic evidence for a useful first-run preview."""
    records = [
        (
            "Maya Patel",
            "maya@example.com",
            "Python SQL Streamlit AWS Docker FastAPI 6 years",
        ),
        (
            "Lucas Martin",
            "lucas@example.com",
            "Python SQL Docker FastAPI Data Engineering 4 years",
        ),
        (
            "Nina Brooks",
            "nina@example.com",
            "Python SQL AWS PySpark Data Engineering 7 years",
        ),
        (
            "Omar Hassan",
            "omar@example.com",
            "Python Streamlit Docker 2 years",
        ),
        (
            "Elena Garcia",
            "elena@example.com",
            "Python SQL AWS 5 years",
        ),
    ]
    return [
        Candidate(
            name=name,
            email=email,
            phone="",
            experience_years=int(text.split()[-2]),
            skills=tuple(
                skill
                for skill in (
                    "Python",
                    "SQL",
                    "Streamlit",
                    "AWS",
                    "Docker",
                    "FastAPI",
                    "PySpark",
                    "Data Engineering",
                )
                if skill.casefold() in text.casefold()
            ),
            text=text,
            source="Demo evidence",
        )
        for name, email, text in records
    ]


def candidate_table(ranked):
    rows = []
    for result in ranked:
        candidate = result.candidate
        rows.append(
            {
                "Candidate": candidate.name,
                "Score": result.total,
                "Required": result.required_coverage,
                "Preferred": result.preferred_coverage,
                "Experience": candidate.experience_years,
                "Missing": ", ".join(result.missing_required) or "None",
                "Status": (
                    "Strong match"
                    if result.total >= 80
                    else "Review"
                    if result.total >= 60
                    else "Needs review"
                ),
                "Source": candidate.source,
            }
        )
    return pd.DataFrame(rows)


def parse_uploaded(files) -> list[Candidate]:
    candidates = []
    for uploaded in files:
        try:
            candidates.append(parse_resume(uploaded.name, uploaded.getvalue()))
        except (ValueError, OSError) as error:
            st.warning(f"Could not read {uploaded.name}: {error}")
    return candidates


with st.sidebar:
    st.title("Candidate Atlas", icon=":material/groups:", anchor=False)
    st.caption("Resume shortlisting workspace")
    st.space("medium")

    uploads = st.file_uploader(
        "Add resumes",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        help="PDF and DOCX files are parsed locally.",
    )
    st.caption("Files stay in this session.")

    st.space("medium")
    st.subheader("Role brief", anchor=False)
    role_title = st.text_input("Role title", value=DEFAULT_JOB.title)
    required_input = st.text_input(
        "Required skills",
        value=", ".join(DEFAULT_JOB.required_skills),
        help="Comma-separated skills.",
    )
    preferred_input = st.text_input(
        "Preferred skills",
        value=", ".join(DEFAULT_JOB.preferred_skills),
        help="Comma-separated skills.",
    )
    minimum_experience = st.number_input(
        "Minimum experience (years)",
        min_value=0,
        max_value=30,
        value=DEFAULT_JOB.minimum_experience,
        step=1,
    )

    if st.button(
        "Reset to demo",
        icon=":material/restart_alt:",
        type="tertiary",
        width="stretch",
    ):
        st.session_state.pop("uploaded_candidates", None)
        st.rerun()

if uploads:
    st.session_state["uploaded_candidates"] = parse_uploaded(uploads)

candidates = st.session_state.get("uploaded_candidates") or demo_candidates()
profile = JobProfile(
    title=role_title,
    required_skills=parse_skill_list(required_input),
    preferred_skills=parse_skill_list(preferred_input),
    minimum_experience=int(minimum_experience),
)
ranked = rank_candidates(candidates, profile)

with st.container(horizontal=True, vertical_alignment="center"):
    with st.container(gap=None):
        st.title("Shortlist with context.", icon=":material/insights:", anchor=False)
        st.caption(
            "Rank resume evidence against a role brief—not by a single chat prompt."
        )
    st.badge(
        "Demo evidence" if not uploads else "Session files",
        icon=":material/verified:",
        color="green",
    )

strong = sum(result.total >= 80 for result in ranked)
average = round(sum(result.total for result in ranked) / len(ranked), 1)
coverage = round(
    sum(result.required_coverage for result in ranked) / len(ranked), 1
)

with st.container(horizontal=True):
    st.metric(
        "Candidates",
        len(ranked),
        "In this run",
        delta_color="gray",
        delta_arrow="off",
        icon=":material/group:",
        border=True,
    )
    st.metric(
        "Strong matches",
        strong,
        f"{round(strong / len(ranked) * 100)}% of candidates",
        delta_color="gray",
        delta_arrow="off",
        icon=":material/auto_awesome:",
        border=True,
    )
    st.metric(
        "Average score",
        f"{average}%",
        "Evidence-weighted",
        delta_color="gray",
        delta_arrow="off",
        icon=":material/query_stats:",
        border=True,
    )
    st.metric(
        "Required coverage",
        f"{coverage}%",
        "Across all candidates",
        delta_color="gray",
        delta_arrow="off",
        icon=":material/task_alt:",
        border=True,
    )

st.space("small")
with st.container(horizontal=True, vertical_alignment="center", gap="medium"):
    view = st.segmented_control(
        "Candidate view",
        ["All candidates", "Strong matches", "Needs review"],
        default="All candidates",
        label_visibility="collapsed",
        key="candidate_view",
    )
    search = st.text_input(
        "Search candidates",
        type="search",
        live=True,
        placeholder="Search candidate or source",
        icon=":material/search:",
        label_visibility="collapsed",
        width=320,
    )

filtered = ranked
if view == "Strong matches":
    filtered = [result for result in filtered if result.total >= 80]
elif view == "Needs review":
    filtered = [result for result in filtered if result.total < 60]
if search:
    needle = search.casefold()
    filtered = [
        result
        for result in filtered
        if needle in result.candidate.name.casefold()
        or needle in result.candidate.source.casefold()
    ]

if not filtered:
    st.info(
        "No candidates match this view. Try another filter.",
        icon=":material/filter_alt_off:",
    )
    st.stop()

table = candidate_table(filtered)
selection = st.dataframe(
    table,
    column_config={
        "Candidate": st.column_config.TextColumn("Candidate", pinned=True),
        "Score": st.column_config.ProgressColumn(
            "Evidence score", min_value=0, max_value=100, format="%d%%"
        ),
        "Required": st.column_config.ProgressColumn(
            "Required", min_value=0, max_value=100, format="%d%%"
        ),
        "Preferred": st.column_config.ProgressColumn(
            "Preferred", min_value=0, max_value=100, format="%d%%"
        ),
        "Experience": st.column_config.NumberColumn(
            "Experience", format="%d years"
        ),
        "Missing": st.column_config.TextColumn("Missing required", width="large"),
        "Status": st.column_config.TextColumn("Status"),
        "Source": st.column_config.TextColumn("Source"),
    },
    hide_index=True,
    on_select="rerun",
    selection_mode="single-row",
    key="candidate_table",
    alt="Ranked resume candidates with evidence scores",
)

selected_rows = selection.selection.rows
if selected_rows:
    selected = filtered[selected_rows[0]]
    candidate = selected.candidate
    with st.container(border=True):
        with st.container(horizontal=True, vertical_alignment="center"):
            with st.container(gap=None):
                st.subheader(candidate.name, anchor=False)
                st.caption(candidate.email or candidate.source)
            st.badge(
                "Strong match"
                if selected.total >= 80
                else "Review"
                if selected.total >= 60
                else "Needs review",
                color="green" if selected.total >= 80 else "orange",
            )
        with st.container(horizontal=True):
            st.metric("Evidence score", f"{selected.total:.1f}%")
            st.metric("Required coverage", f"{selected.required_coverage:.1f}%")
            st.metric("Experience", f"{candidate.experience_years} years")
        st.caption(
            f"Matched required: {', '.join(selected.matched_required) or 'None'}"
        )
        st.caption(
            f"Missing required: {', '.join(selected.missing_required) or 'None'}"
        )
        with st.expander("Resume evidence", icon=":material/description:"):
            st.write(candidate.text)

with st.container(horizontal=True, vertical_alignment="center"):
    st.caption("Scores reflect explicit resume evidence, not inferred hiring decisions.")
    st.download_button(
        "Download shortlist",
        table.to_csv(index=False),
        file_name="candidate_shortlist.csv",
        mime="text/csv",
        icon=":material/download:",
        type="tertiary",
        on_click="ignore",
    )