from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import streamlit as st

from radlex_order_harmonizer.data_loader import load_radlex
from radlex_order_harmonizer.matcher import batch_match
from radlex_order_harmonizer.models import AdjudicationStatus
from radlex_order_harmonizer.reporter import finalize_adjudications, results_to_dataframe

st.set_page_config(
    page_title="RadLex Order Harmonizer",
    layout="wide",
)

st.title("RadLex Order Harmonizer")
st.markdown(
    "Map local radiology procedure names to standardized RadLex Playbook identifiers."
)


@st.cache_data
def get_radlex_entries(cache_dir: str | None):
    with st.spinner("Downloading RadLex Playbook..."):
        return load_radlex(cache_dir=Path(cache_dir).expanduser() if cache_dir else None)


try:
    entries = get_radlex_entries(os.environ.get("RADLEX_CACHE_DIR"))
except (OSError, RuntimeError, UnicodeError, ValueError) as exc:
    st.error(f"Unable to load the RadLex Playbook: {exc}")
    st.info("Download the accepted Playbook CSV and place it in the configured cache directory.")
    st.stop()
st.sidebar.success(f"Loaded {len(entries)} RadLex entries")

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV with local procedure names",
    type=["csv"],
)

name_column = st.sidebar.text_input("Name column", "local_name")
max_candidates = st.sidebar.slider("Max candidates", 1, 10, 5)
min_score = st.sidebar.slider("Min score", 0.0, 1.0, 0.3)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

    if name_column not in df.columns:
        st.error(f"Column '{name_column}' not found. Available: {list(df.columns)}")
        st.stop()

    local_names = df[name_column].dropna().astype(str).tolist()

    if st.sidebar.button("Run Matching"):
        with st.spinner(f"Matching {len(local_names)} names..."):
            results = batch_match(local_names, entries, max_candidates, min_score)
            results_df = results_to_dataframe(results)

        st.session_state["results_df"] = results_df

if "results_df" in st.session_state:
    results_df = st.session_state["results_df"]

    col1, col2, col3, col4 = st.columns(4)
    st.subheader("Match Results")
    edited_df = st.data_editor(
        results_df,
        column_config={
            "adjudication": st.column_config.SelectboxColumn(
                "Adjudication",
                options=[s.value for s in AdjudicationStatus],
                required=True,
            ),
            "audit_notes": st.column_config.TextColumn("Audit Notes"),
        },
        disabled=[
            column
            for column in results_df.columns
            if column not in {"adjudication", "audit_notes"}
        ],
        hide_index=True,
        use_container_width=True,
    )

    statuses = edited_df["adjudication"].astype(str).str.lower()
    mapped = int((statuses == AdjudicationStatus.ACCEPTED.value).sum())
    pending = int((statuses == AdjudicationStatus.PENDING.value).sum())
    total = len(edited_df)
    col1.metric("Total", total)
    col2.metric("Mapped", mapped)
    col3.metric("Pending", pending)
    col4.metric("Coverage", f"{mapped / total if total else 0:.1%}")

    finalized_df = finalize_adjudications(edited_df)
    st.download_button(
        label="Download Adjudicated CSV",
        data=finalized_df.to_csv(index=False),
        file_name="adjudicated_results.csv",
        mime="text/csv",
    )

    st.subheader("Distribution by Strategy")
    strategy_counts = edited_df["suggested_strategy"].value_counts()
    st.bar_chart(strategy_counts)

    st.subheader("Score Distribution")
    st.scatter_chart(edited_df, x=edited_df.index, y="suggested_score")
