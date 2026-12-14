import numpy as np
import pandas as pd
import pytest

from mlclean import audit


@pytest.fixture
def churn_df():
    rng = np.random.default_rng(0)
    n = 400
    churn = rng.integers(0, 2, n)
    df = pd.DataFrame(
        {
            "customer_id": [f"C{i:05d}" for i in range(n)],
            "age": rng.integers(18, 80, n).astype(float),
            "plan": rng.choice(["basic", "pro", "Basic ", "enterprise"], n),
            "spend": rng.gamma(2.0, 50.0, n),
            "constant": 1,
            "cancellation_flag": churn,  # perfect leak
            "churn": churn,
        }
    )
    df.loc[rng.choice(n, 30, replace=False), "age"] = np.nan
    return pd.concat([df, df.iloc[:5]], ignore_index=True)  # 5 duplicate rows


def checks_found(report):
    return {issue.check for issue in report.issues}


def test_audit_finds_the_planted_issues(churn_df):
    report = audit(churn_df, target="churn")

    found = checks_found(report)
    assert "missing_values" in found
    assert "duplicate_rows" in found
    assert "constant_column" in found
    assert "id_column" in found
    assert "target_leakage" in found
    assert "whitespace_padding" in found

    leak = next(i for i in report.issues if i.check == "target_leakage")
    assert leak.columns == ["cancellation_flag"]
    assert leak.severity == "critical"


def test_task_is_inferred_as_classification(churn_df):
    report = audit(churn_df, target="churn")
    assert report.context.task == "classification"


def test_unknown_target_raises(churn_df):
    with pytest.raises(ValueError, match="not in the DataFrame"):
        audit(churn_df, target="nope")


def test_clean_audit_has_no_issues():
    rng = np.random.default_rng(5)
    df = pd.DataFrame(
        {
            "a": rng.normal(size=100),
            "b": list("abcd") * 25,
            "y": rng.integers(0, 2, 100),
        }
    )
    report = audit(df, target="y")
    assert report.issues == []


def test_report_renders_every_format(churn_df, tmp_path):
    report = audit(churn_df, target="churn")

    text = report.to_text()
    assert "mlclean audit report" in text
    assert "CRITICAL" in text

    md = report.to_markdown(tmp_path / "report.md")
    assert "| Severity |" in md
    assert (tmp_path / "report.md").exists()

    report.to_json(tmp_path / "report.json")
    assert (tmp_path / "report.json").exists()


def test_imbalance_flagged_for_rare_positive_class():
    df = pd.DataFrame(
        {
            "x": np.random.default_rng(1).normal(size=300),
            "y": [1] * 12 + [0] * 288,
        }
    )
    report = audit(df, target="y")
    assert "class_imbalance" in checks_found(report)


@pytest.fixture
def records_with_duplicate_ids():
    return pd.DataFrame(
        {"uid": ["u1", "u2", "u1", "u3"], "units": [2, 2, 2, 3]}
    )


@pytest.mark.parametrize("name", ["nosuchcol", " uid", "uid ", "UID"])
def test_id_columns_unknown_name_is_reported(records_with_duplicate_ids, name):
    baseline = audit(records_with_duplicate_ids)
    report = audit(records_with_duplicate_ids, id_columns=[name])
    warnings = [issue for issue in report.issues if issue.check == "unknown_id_column"]
    assert len(warnings) == 1
    assert warnings[0].columns == [name]
    assert warnings[0].severity == "medium"
    assert repr(name) in warnings[0].message
    assert [issue for issue in report.issues if issue not in warnings] == baseline.issues
    assert "duplicate_rows" in checks_found(report)
    assert "duplicate_rows_ignoring_ids" not in checks_found(report)


def test_id_columns_keeps_valid_names_with_an_unknown_name(records_with_duplicate_ids):
    exact = audit(records_with_duplicate_ids, id_columns=["uid"])
    mixed = audit(records_with_duplicate_ids, id_columns=["uid", "nosuchcol"])
    assert "unknown_id_column" not in checks_found(exact)
    assert "unknown_id_column" in checks_found(mixed)
    assert [
        issue for issue in mixed.issues if issue.check != "unknown_id_column"
    ] == exact.issues
    duplicate = next(
        issue for issue in exact.issues if issue.check == "duplicate_rows_ignoring_ids"
    )
    assert duplicate.columns == ["uid"]
    assert duplicate.details["duplicates_ignoring_ids"] == 2


def test_id_columns_accepts_real_api_label_with_whitespace(records_with_duplicate_ids):
    named = records_with_duplicate_ids.rename(columns={"uid": " uid"})
    report = audit(named, id_columns=[" uid"])
    assert "unknown_id_column" not in checks_found(report)
    assert "duplicate_rows_ignoring_ids" in checks_found(report)
    assert audit(named, id_columns=[]).issues == audit(named).issues
