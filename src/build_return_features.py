from pathlib import Path
import pandas as pd

from .config import DATA_PROCESSED


def build_return_features() -> None:
    # Load master dataset
    input_path = DATA_PROCESSED / "market_master_daily.csv"
    df = pd.read_csv(input_path)

    # Parse date and ensure chronological order
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    # Compute daily returns
    btc_ret = df["btc_close"].pct_change()
    gold_ret = df["gold_close"].pct_change()

    # Build feature dataframe (only derived features)
    features = pd.DataFrame({
        "date": df["date"],
        "btc_ret": btc_ret,
        "gold_ret": gold_ret
    })

    # Drop rows with NaN returns
    features = features.dropna().copy()

    # Higher moment features
    features["btc_ret_sq"] = features["btc_ret"] ** 2
    features["btc_ret_cu"] = features["btc_ret"] ** 3
    features["btc_ret_qt"] = features["btc_ret"] ** 4

    features["gold_ret_sq"] = features["gold_ret"] ** 2
    features["gold_ret_cu"] = features["gold_ret"] ** 3
    features["gold_ret_qt"] = features["gold_ret"] ** 4

    # Cross-product for correlation
    features["btc_gold_cross"] = features["btc_ret"] * features["gold_ret"]

    # Save dataset
    output_path = DATA_PROCESSED / "market_return_features.csv"
    features.to_csv(output_path, index=False)

    print(f"Return features dataset saved to {output_path}")


if __name__ == "__main__":
    build_return_features()