from __future__ import annotations

import pandas as pd


def generate_signals(df: pd.DataFrame, short_window: int = 10, long_window: int = 30) -> pd.DataFrame:
    if "SMA_10" not in df.columns or "SMA_30" not in df.columns:
        raise ValueError("Os indicadores SMA_10 e SMA_30 devem estar presentes no DataFrame.")

    signals = pd.DataFrame(index=df.index)
    signals["signal"] = 0
    signals.loc[
        (df["SMA_10"] > df["SMA_30"]) &
        (df["SMA_10"].shift(1) <= df["SMA_30"].shift(1)),
        "signal",
    ] = 1
    signals.loc[
        (df["SMA_10"] < df["SMA_30"]) &
        (df["SMA_10"].shift(1) >= df["SMA_30"].shift(1)),
        "signal",
    ] = -1
    return signals
