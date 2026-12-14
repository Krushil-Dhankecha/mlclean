import json

import numpy as np
import pandas as pd
import pytest

from mlclean.cli import main


@pytest.fixture
def csv_with_leak(tmp_path):
    rng = np.random.default_rng(7)
    n = 200
    churn = rng.integers(0, 2, n)
    df = pd.DataFrame(
        {
            "age": rng.integers(18, 80, n),
            "leak": churn,
            "churn": churn,
        }
    )
    path = tmp_path / "data.csv"
    df.to_csv(path, index=False)
    return path


def test_audit_prints_report(csv_with_leak, capsys):
    code = main(["audit", str(csv_with_leak), "--target", "churn"])
    out = capsys.readouterr().out
    assert code == 0
    assert "mlclean audit report" in out
    assert "leak" in out


def test_fail_on_gates_the_exit_code(csv_with_leak):
    assert main(["audit", str(csv_with_leak), "--target", "churn", "--fail-on", "high"]) == 1
    # nothing at critical/high in a clean file
    clean = csv_with_leak.parent / "clean.csv"
    pd.DataFrame(
        {"a": np.random.default_rng(0).normal(size=100), "y": [0, 1] * 50}
    ).to_csv(clean, index=False)
    assert main(["audit", str(clean), "--target", "y", "--fail-on", "high"]) == 0


def test_report_files_are_written(csv_with_leak, tmp_path):
    json_path = tmp_path / "r.json"
    md_path = tmp_path / "r.md"
    main(
        [
            "audit",
            str(csv_with_leak),
            "--target",
            "churn",
            "--json",
            str(json_path),
            "--markdown",
            str(md_path),
        ]
    )
    assert json_path.exists() and md_path.exists()


def test_version_flag():
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0


@pytest.mark.parametrize("names", ["a, b", " a, , b, \t"])
def test_cli_id_columns_strips_whitespace(tmp_path, names):
    source = tmp_path / "shipments.csv"
    source.write_text("a,b,units\nu1,v1,2\nu2,v2,2\nu3,v3,3\n", encoding="utf-8")
    output = tmp_path / "report.json"

    args = ["audit", str(source), "--id-columns", names, "--json", str(output)]
    assert main(args) == 0

    issues = json.loads(output.read_text(encoding="utf-8"))["issues"]
    assert all(issue["check"] != "unknown_id_column" for issue in issues)
    duplicate = next(
        issue for issue in issues if issue["check"] == "duplicate_rows_ignoring_ids"
    )
    assert duplicate["columns"] == ["a", "b"]
    assert duplicate["details"]["duplicates_ignoring_ids"] == 1


def test_cli_id_columns_warns_and_writes_report(tmp_path, capsys):
    source = tmp_path / "shipments.csv"
    source.write_text("uid,units\nu1,2\nu1,2\nu2,3\n", encoding="utf-8")
    output = tmp_path / "report.json"
    args = ["audit", str(source), "--id-columns", "missing", "--json", str(output)]
    assert main(args) == 0

    issues = json.loads(output.read_text(encoding="utf-8"))["issues"]
    by_check = {issue["check"]: issue for issue in issues}
    assert by_check["unknown_id_column"]["severity"] == "medium"
    assert by_check["unknown_id_column"]["columns"] == ["missing"]
    assert by_check["duplicate_rows"]["details"]["duplicates"] == 1
    assert "'missing'" in capsys.readouterr().out
