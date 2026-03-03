import numpy as np
import pandas as pd

def add_log_returns(df: pd.DataFrame, price_col: str, out_col: str) -> pd.DataFrame:
    df = df.sort_values("date").copy()
    p = df[price_col].astype(float)
    df[out_col] = np.log(p / p.shift(1))
    return df

def max_drawdown(series: pd.Series) -> float:
    x = series.astype(float)
    cum = (1 + x.fillna(0)).cumprod()
    peak = cum.cummax()
    dd = (cum / peak) - 1.0
    return float(dd.min())
