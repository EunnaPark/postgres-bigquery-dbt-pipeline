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


def is_duplicate_id(values: pd.Series) -> pd.Series:
    """Return True for every row whose ID appears more than once.

    All copies are flagged, not only the later ones, because the file does
    not say which copy is correct. Empty IDs return False, because
    is_missing_id reports them. Strip the values first.
    """
    return ~is_missing_id(values) & values.duplicated(keep=False)


def parse_order_date(values: pd.Series) -> pd.Series:
    """Convert YYYY-MM-DD strings to dates.

    Anything else, such as "2024-13-01", "01/05/2024" or an empty string,
    becomes NaT so the "Invalid order date" check can reject it.
    """
    return pd.to_datetime(values, format="%Y-%m-%d", errors="coerce")


def parse_amount(values: pd.Series) -> pd.Series:
    """Convert amount strings to numbers.

    "10.50" becomes 10.5 and "-3" becomes -3.0. Text that is not a number,
    such as "abc" or an empty string, becomes NaN so the "Invalid amount"
    check can reject it.
    """
    return pd.to_numeric(values, errors="coerce")
