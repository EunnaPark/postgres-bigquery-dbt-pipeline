import pandas as pd

from order_validation import (
    is_duplicate_id,
    is_invalid_id,
    is_missing_id,
    is_negative_amount,
    is_valid_status,
    is_zero_completed_amount,
    normalize_status,
    parse_amount,
    parse_order_date,
)


def test_trims_and_lowercases_status():
    status = pd.Series([" COMPLETED ", "Pending", "cancelled  "])

    result = normalize_status(status)

    assert result.tolist() == ["completed", "pending", "cancelled"]


def test_keeps_already_clean_status():
    status = pd.Series(["refunded"])

    assert normalize_status(status).tolist() == ["refunded"]


def test_keeps_empty_status_empty():
    # An empty status must stay "" so the status check rejects it.
    status = pd.Series(["", "   "])

    assert normalize_status(status).tolist() == ["", ""]


def test_keeps_inner_spaces():
    # Only surrounding spaces are removed; "on hold" is not a valid status
    # and should reach the status check unchanged.
    status = pd.Series([" On Hold "])

    assert normalize_status(status).tolist() == ["on hold"]

def test_valid_status():
    status = pd.Series(["pending", "completed", "cancelled", "refunded"])
    assert is_valid_status(status).tolist() == [True, True, True, True]


def test_invalid_status():
    status = pd.Series(["!!!!"])
    assert is_valid_status(status).tolist() == [False]


def test_empty_status():
    status = pd.Series([""])
    assert is_valid_status(status).tolist() == [False]


def test_negative_amount():
    amount = pd.Series([-1.0, 0.0, 5.0, float("nan")])
    assert is_negative_amount(amount).tolist() == [True, False, False, False]


def test_is_zero_completed_amount():
    status = pd.Series(["completed", "pending", "completed"])
    amount = pd.Series([0.0,          0.0,       5.0])
    assert is_zero_completed_amount(status, amount).tolist() == [True, False, False]


def test_is_missing_id():
    ids = pd.Series(["12596684", ""])
    assert is_missing_id(ids).tolist() == [False, True]


def test_is_invalid_id():
    ids = pd.Series(["12596684", "", "-56", "5.2", "abc", "007", "0"])
    assert is_invalid_id(ids).tolist() == [False, False, True, True, True, False, True]


def test_is_duplicate_id():
    # Both copies of "1" are flagged; the two empty IDs are left to is_missing_id.
    ids = pd.Series(["1", "2", "1", "", ""])
    assert is_duplicate_id(ids).tolist() == [True, False, True, False, False]


def test_parse_order_date():
    dates = pd.Series(["2024-01-05", "2024-13-01", "", "01/05/2024"])

    result = parse_order_date(dates)

    assert result[0] == pd.Timestamp("2024-01-05")
    assert result.isna().tolist() == [False, True, True, True]


def test_parse_amount():
    amounts = pd.Series(["10.50", "-3", "abc", ""])

    result = parse_amount(amounts)

    # NaN never equals NaN, so compare the numbers and the failures separately.
    assert result[:2].tolist() == [10.5, -3.0]
    assert result.isna().tolist() == [False, False, True, True]
