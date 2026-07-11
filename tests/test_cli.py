from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pandas as pd
from typer.testing import CliRunner

import radlex_order_harmonizer.cli as cli
from radlex_order_harmonizer.models import RadLexEntry

runner = CliRunner()


def _entry() -> RadLexEntry:
    return RadLexEntry(
        rpid="RPID1",
        letter_code="",
        short_name="CT Abd w/wo",
        long_name="CT Abdomen with and without IV Contrast",
        modality="CT",
        playbook_type="RADIOLOGY ORDERABLE",
        population="",
        body_region="ABDOMEN",
        body_region_2="",
        body_region_3="",
        modality_modifier="",
        modality_modifier_2="",
        procedure_modifier="",
        procedure_modifier_2="",
        anatomic_focus="",
        anatomic_focus_2="",
        laterality="",
        reason_for_exam="",
        technique="",
        pharmaceutical="WITHOUT THEN WITH IV CONTRAST",
        pharmaceutical_2="",
        view="",
        view_2="",
        view_3="",
        view_4="",
        rids="",
    )


def test_demo_command_uses_suggestions_for_accuracy(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(cli, "load_radlex", lambda **_kwargs: [_entry()])
    output = tmp_path / "demo"

    result = runner.invoke(cli.app, ["demo", "--output", str(output), "--n", "4"])

    assert result.exit_code == 0, result.output
    assert "Top-1 accuracy" in result.output
    frame = pd.read_csv(output / "matching_results.csv")
    assert frame["suggested_rpid"].eq("RPID1").all()
    assert frame["selected_rpid"].isna().all()


def test_match_and_adjudicate_commands_preserve_review_boundary(
    monkeypatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(cli, "load_radlex", lambda **_kwargs: [_entry()])
    source = tmp_path / "orders.csv"
    pd.DataFrame({"local_name": ["CT Abd w/wo", "CT Abd w/wo"]}).to_csv(
        source, index=False
    )
    match_output = tmp_path / "match"

    matched = runner.invoke(
        cli.app,
        ["match", "--csv", str(source), "--output", str(match_output)],
    )

    assert matched.exit_code == 0, matched.output
    review = pd.read_csv(match_output / "matching_results.csv")
    assert review["suggested_rpid"].eq("RPID1").all()
    assert review["selected_rpid"].isna().all()
    review["accept"] = [True, False]
    review_path = tmp_path / "review.csv"
    review.to_csv(review_path, index=False)

    adjudicated_output = tmp_path / "adjudicated"
    adjudicated = runner.invoke(
        cli.app,
        [
            "adjudicate",
            "--csv",
            str(review_path),
            "--output",
            str(adjudicated_output),
        ],
    )

    assert adjudicated.exit_code == 0, adjudicated.output
    finalized = pd.read_csv(adjudicated_output / "adjudicated_results.csv")
    assert finalized.loc[0, "selected_rpid"] == "RPID1"
    assert pd.isna(finalized.loc[1, "selected_rpid"])
    assert finalized["adjudication"].tolist() == ["accepted", "rejected"]


def test_adjudicate_command_rejects_legacy_file_without_suggestions(tmp_path: Path) -> None:
    source = tmp_path / "legacy.csv"
    pd.DataFrame({"local_name": ["CT"], "accept": [True]}).to_csv(source, index=False)

    result = runner.invoke(cli.app, ["adjudicate", "--csv", str(source)])

    assert result.exit_code == 1
    assert "Missing suggestion columns" in result.output


def test_serve_command_constructs_streamlit_process(monkeypatch) -> None:
    calls: list[list[str]] = []

    def fake_run(command: list[str], *, check: bool):
        assert check is False
        calls.append(command)
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(cli.subprocess, "run", fake_run)

    result = runner.invoke(cli.app, ["serve", "--host", "127.0.0.1", "--port", "8765"])

    assert result.exit_code == 0, result.output
    assert calls and calls[0][-4:] == ["--server.address", "127.0.0.1", "--server.port", "8765"]
