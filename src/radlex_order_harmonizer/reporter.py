from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd

from .models import AdjudicationStatus, HarmonizationReport, MatchResult


def results_to_dataframe(results: list[MatchResult]) -> pd.DataFrame:
    rows = []
    for r in results:
        suggestion = r.suggested or (r.best_candidate.entry if r.best_candidate else None)
        suggested_rpid = r.suggested_rpid or (suggestion.rpid if suggestion else "")
        suggested_score = (
            r.suggested_score
            if r.suggested_score is not None
            else (r.best_candidate.score if r.best_candidate else 0.0)
        )
        suggested_strategy = r.suggested_strategy or (
            r.best_candidate.strategy.value if r.best_candidate else ""
        )
        rows.append(
            {
                "local_name": r.local_name,
                "normalized": r.normalized.normalized,
                "detected_modality": r.normalized.modality or "",
                "detected_body_parts": "; ".join(r.normalized.body_parts),
                "detected_contrast": r.normalized.contrast_status or "",
                "detected_laterality": r.normalized.laterality or "",
                "suggested_rpid": suggested_rpid,
                "suggested_rpid_short_name": suggestion.short_name if suggestion else "",
                "suggested_rpid_long_name": suggestion.long_name if suggestion else "",
                "suggested_score": suggested_score,
                "suggested_strategy": suggested_strategy,
                "selected_rpid": r.selected_rpid or "",
                "selected_rpid_short_name": r.selected.short_name if r.selected else "",
                "selected_rpid_long_name": r.selected.long_name if r.selected else "",
                "selected_score": r.selected_score or 0.0,
                "selected_strategy": r.selected_strategy or "",
                "candidate_rpids": "; ".join(
                    f"{c.entry.rpid}={c.score:.2f}" for c in r.candidates
                ),
                "adjudication": r.adjudication.value,
                "audit_notes": r.audit_notes or "",
            }
        )
    return pd.DataFrame(rows)


def finalize_adjudications(df: pd.DataFrame) -> pd.DataFrame:
    """Promote suggestions only for rows explicitly marked accepted."""
    finalized = df.copy()
    mappings = {
        "selected_rpid": "suggested_rpid",
        "selected_rpid_short_name": "suggested_rpid_short_name",
        "selected_rpid_long_name": "suggested_rpid_long_name",
        "selected_score": "suggested_score",
        "selected_strategy": "suggested_strategy",
    }
    missing = [column for column in mappings.values() if column not in finalized.columns]
    if missing:
        raise ValueError(f"Missing suggestion columns: {', '.join(missing)}")
    if "adjudication" not in finalized.columns:
        raise ValueError("Missing adjudication column")

    accepted = (
        finalized["adjudication"].astype(str).str.strip().str.lower()
        == AdjudicationStatus.ACCEPTED.value
    )
    for selected_column, suggested_column in mappings.items():
        finalized[selected_column] = None
        finalized.loc[accepted, selected_column] = finalized.loc[accepted, suggested_column]
    return finalized


def export_csv(
    results: list[MatchResult],
    output_path: Path,
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df = results_to_dataframe(results)
    df.to_csv(output_path, index=False)
    return output_path


def export_audit_trail(
    results: list[MatchResult],
    output_path: Path,
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for r in results:
        if r.adjudication == AdjudicationStatus.ACCEPTED:
            rows.append(
                {
                    "local_name": r.local_name,
                    "mapped_rpid": r.selected_rpid,
                    "mapped_to": r.selected.short_name if r.selected else "",
                    "confidence": r.selected_score,
                    "strategy": r.selected_strategy,
                    "timestamp": datetime.now().isoformat(),
                    "notes": r.audit_notes or "",
                }
            )
    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)
    return output_path


def build_report(results: list[MatchResult]) -> HarmonizationReport:
    total = len(results)
    mapped = sum(
        1 for r in results if r.adjudication == AdjudicationStatus.ACCEPTED
    )
    pending = sum(
        1 for r in results if r.adjudication == AdjudicationStatus.PENDING
    )
    unmapped = total - mapped - pending
    return HarmonizationReport(
        results=results,
        total=total,
        mapped=mapped,
        unmapped=unmapped,
        pending=pending,
    )
