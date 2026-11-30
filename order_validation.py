import pandas as pd


def normalize_status(status: pd.Series) -> pd.Series:
    """Trim surrounding spaces and lowercase each order status.

    " COMPLETED " becomes "completed". Spaces inside a value are kept,
    and an empty status stays empty so the status check can reject it.
    """
    return status.str.strip().str.lower()
    

def is_valid_status(status: pd.Series) -> pd.Series:
    """Return True for each status that is an allowed order status.

    Allowed values are pending, completed, cancelled and refunded. The check
    is exact, so pass statuses through normalize_status first: " Completed "
    and an empty status both return False.
    """
    allowed_statuses = ["pending", "completed", "cancelled", "refunded"]
    return status.isin(allowed_statuses)

def is_negative_amount(amount: pd.Series) -> pd.Series:
    """Return True for each amount that is below zero.

    Zero and positive amounts return False. Amounts that failed to parse
    (NaN) also return False; the "Invalid amount" check rejects those.
    """
    return amount < 0


def is_zero_completed_amount(status: pd.Series, amount: pd.Series) -> pd.Series:
    """Return True for each order that is completed but has an amount of zero.

    A completed order must have a positive amount. Pending, cancelled and
    refunded orders with a zero amount return False, and so do completed
    orders with a positive amount. Pass statuses through normalize_status first.
    """

    zero_completed_amount = (
        status.eq("completed")
        & amount.eq(0)
    )
    return zero_completed_amount


def is_missing_id(values: pd.Series) -> pd.Series:
    """Return True for each ID that is an empty string.

    Works for any ID column, such as order_id or customer_id. Strip the
    values first: "   " is not empty until surrounding spaces are removed.
    """
    return values.eq("")


def is_invalid_id(values: pd.Series) -> pd.Series:
    """Return True for each ID that is present but not a positive integer.

    "-56", "5.2", "abc" and "0" return True. "12" returns False, and so does
    "007", which is read as 7. An empty ID also returns False, because
    is_missing_id reports it, so a blank row is not rejected twice.
    Strip the values first.
    """
    valid_positive_integer = values.str.fullmatch(r"[0-9]+") & (
        pd.to_numeric(values, errors="coerce") > 0
    )

    return ~is_missing_id(values) & ~valid_positive_integer
