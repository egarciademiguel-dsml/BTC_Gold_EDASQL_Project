import pandas as pd

def ensure_datetime_utc(s: pd.Series) -> pd.DatetimeIndex:
    dt = pd.to_datetime(s, utc=True, errors="coerce")
    if dt.isna().any():
        raise ValueError("Found non-parsable datetimes in input.")
    return dt
