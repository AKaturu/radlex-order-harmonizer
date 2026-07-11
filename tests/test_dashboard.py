from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).parents[1] / "src" / "radlex_order_harmonizer" / "dashboard.py"


def test_dashboard_loads_accepted_local_playbook(monkeypatch, tmp_path: Path) -> None:
    cache = tmp_path / "radlex-cache"
    cache.mkdir()
    (cache / "radlex-playbook-complete.csv").write_text(
        "RPID,LETTER_CODE,SHORT_NAME,LONG_NAME,MODALITY,PLAYBOOK_TYPE,BODY_REGION\n"
        "RPID1,,CT Abdomen,CT Abdomen with Contrast,CT,RADIOLOGY ORDERABLE,ABDOMEN\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("RADLEX_CACHE_DIR", str(cache))

    app = AppTest.from_file(str(APP_PATH), default_timeout=10).run()

    assert not app.exception
    assert app.title[0].value == "RadLex Order Harmonizer"
    assert any("Loaded 1 RadLex entries" in item.value for item in app.success)
    assert _widget_labels(app.sidebar) >= {
        "Upload CSV with local procedure names",
        "Name column",
        "Max candidates",
        "Min score",
    }


def _widget_labels(container) -> set[str]:
    labels: set[str] = set()
    for element_type in (container.file_uploader, container.text_input, container.slider):
        labels.update(item.label for item in element_type)
    return labels
