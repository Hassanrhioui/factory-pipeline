import pandas as pd

from clean import clean


def make_df(rows):
    return pd.DataFrame(rows, columns=["machine", "timestamp", "temperature"])


def reasons(rows):
    return clean(make_df(rows))["reject_reason"].tolist()


def test_valid_row_is_kept():
    assert reasons([["M1", "2026-01-01 08:00:00", "70.5"]]) == [""]


def test_machine_names_are_standardised():
    result = clean(make_df([[" m2 ", "2026-01-01 08:00:00", "70.5"]]))
    assert result["machine"].iloc[0] == "M2"


def test_mixed_date_format_is_repaired_not_rejected():
    assert reasons([["M1", "2026/01/01 20:00:00", "70.5"]]) == [""]


def test_invalid_timestamp_is_rejected():
    assert reasons([["M1", "not a date", "70.5"]]) == ["invalid timestamp"]


def test_missing_or_text_temperature_is_rejected():
    rows = [
        ["M1", "2026-01-01 08:00:00", ""],
        ["M1", "2026-01-01 08:05:00", "abc"],
    ]
    expected = "missing or non-numeric temperature"
    assert reasons(rows) == [expected, expected]


def test_out_of_range_temperature_is_rejected():
    rows = [
        ["M1", "2026-01-01 08:00:00", "999"],
        ["M1", "2026-01-01 08:05:00", "-50"],
    ]
    assert reasons(rows) == ["temperature outside 0.0-120.0"] * 2


def test_duplicate_row_is_rejected_but_first_is_kept():
    row = ["M1", "2026-01-01 08:00:00", "70.5"]
    assert reasons([row, row]) == ["", "duplicate row"]