from __future__ import annotations

from typing import Sequence

import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import SMAIndicator

DEFAULT_FEATURES = ["Open", "High", "Low", "Close", "Volume", "RSI", "SMA_10", "SMA_30"]


def add_technical_indicators(
    df: pd.DataFrame,
    rsi_window: int = 14,
    sma_short: int = 10,
    sma_long: int = 30,
) -> pd.DataFrame:
    df = df.copy()
    df["RSI"] = RSIIndicator(close=df["Close"], window=rsi_window).rsi()
    df["SMA_10"] = SMAIndicator(close=df["Close"], window=sma_short).sma_indicator()
    df["SMA_30"] = SMAIndicator(close=df["Close"], window=sma_long).sma_indicator()
    return df


def create_target(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Target"] = (df["Close"].shift(-1) > df["Close"]).astype(int)
    return df


def build_features(
    df: pd.DataFrame, features: Sequence[str] = DEFAULT_FEATURES
) -> tuple[pd.DataFrame, pd.Series]:
    df = df.dropna()
    X = df.loc[:, features]
    y = df.loc[:, "Target"]
    return X, y
