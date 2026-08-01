import pandas as pd


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate time-series features for demand forecasting.
    """

    df = df.copy()

    df["sale_date"] = pd.to_datetime(df["sale_date"])

    df = df.sort_values(["product_name", "sale_date"])

    df["day_of_week"] = df["sale_date"].dt.dayofweek
    df["month"] = df["sale_date"].dt.month
    df["day_of_month"] = df["sale_date"].dt.day

    grouped = df.groupby("product_name")["quantity_sold"]

    df["lag_1"] = grouped.shift(1)

    df["lag_7"] = grouped.shift(7)

    df["rolling_mean_7"] = grouped.transform(
        lambda s: s.shift(1).rolling(7, min_periods=1).mean()
    )

    df["rolling_std_7"] = grouped.transform(
        lambda s: s.shift(1).rolling(7, min_periods=2).std()
    )

    return df