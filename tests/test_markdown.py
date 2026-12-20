import json

import pandas as pd

from mlclean import audit
from mlclean.issues import DataIssue


def test_markdown_escapes_pipes_in_class_labels_and_column_names(tmp_path):
    df = pd.DataFrame({"rev|cost": 1, "plan": ["basic"] * 580 + ["trial|free"] * 20})
    report = audit(df, target="plan")
    path = tmp_path / "report.md"
    md = report.to_markdown(path)

    assert path.read_text(encoding="utf-8") == md
    assert r"trial\|free" in md
    assert r"`rev\|cost`" in md
    rows = [line for line in md.splitlines() if line.startswith("|")]
    assert len(rows) == len(report.issues) + 2
    assert all(row.replace(r"\|", "").count("|") == 5 for row in rows)

    assert "trial|free" in report.to_text()
    assert "trial|free" in report.to_json()


def test_markdown_keeps_multiline_values_in_one_row():
    report = audit(pd.DataFrame({"x": [1, 2]}))
    issue = DataIssue(
        check="example",
        severity="medium",
        message="one|two\r\nthree",
        columns=["first\nline", "a|b"],
        recommendation="check\rx|y",
    )
    report.issues = [issue]
    original_text = report.to_text()
    original_json = report.to_json()

    assert report.to_markdown().splitlines()[-1] == (
        r"| MEDIUM | one\|two three | `first line`, `a\|b` | check x\|y |"
    )
    assert report.to_text() == original_text
    assert report.to_json() == original_json
    assert json.loads(original_json)["issues"] == [issue.to_dict()]
