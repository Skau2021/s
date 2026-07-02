from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {"Open", "High", "Low", "Close", "Volume"}


def generate_dummy_data(periods: int = 5000, seed: int = 42) -> pd.DataFrame:
    np.random.seed(seed)
    dates = pd.date_range(start="2026-01-01", periods=periods, freq="1min")
    close = 100 + np.cumsum(np.random.normal(0, 0.1, periods))
    open_p = close - np.random.normal(0, 0.05, periods)
    high = np.maximum(open_p, close) + np.abs(np.random.normal(0, 0.03, periods))
    low = np.minimum(open_p, close) - np.abs(np.random.normal(0, 0.03, periods))
    volume = np.random.randint(100, 1000, periods)

    return pd.DataFrame(
        {
            "Open": open_p,
            "High": high,
            "Low": low,
            "Close": close,
            "Volume": volume,
        },
        index=dates,
    )


def _set_datetime_index_if_available(df: pd.DataFrame) -> pd.DataFrame:
    first_column = df.columns[0]
    if first_column in REQUIRED_COLUMNS:
        return df

    parsed = pd.to_datetime(df.iloc[:, 0], errors="coerce", infer_datetime_format=True)
    valid_dates = parsed.notna().sum()
    if valid_dates >= len(df) * 0.75:
        df.index = parsed
        df.index.name = "Date"
        df = df.iloc[:, 1:]
    return df


def load_data(csv_path: Optional[Path] = None, periods: int = 5000) -> pd.DataFrame:
    if csv_path is None:
        print("Nenhum arquivo CSV informado. Usando dados fictícios para demonstração.")
        return generate_dummy_data(periods=periods)

    csv_path = Path(csv_path).expanduser()
    if not csv_path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {csv_path}")

    df = pd.read_csv(csv_path, low_memory=False)
    if df.empty:
        raise ValueError("O arquivo CSV está vazio ou não pôde ser lido corretamente.")

    df = _set_datetime_index_if_available(df)
    missing_columns = REQUIRED_COLUMNS - set(df.columns)
    if missing_columns:
        raise ValueError(
            "O CSV precisa conter as colunas: " + ", ".join(sorted(missing_columns))
        )

    return df
