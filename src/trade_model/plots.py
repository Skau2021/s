from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd


def plot_price_and_indicators(df: pd.DataFrame, signals: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(14, 8))

    ax.plot(df.index, df["Close"], label="Close", color="black", linewidth=1.2)
    ax.plot(df.index, df["SMA_10"], label="SMA 10", color="blue", linewidth=0.9)
    ax.plot(df.index, df["SMA_30"], label="SMA 30", color="orange", linewidth=0.9)

    buys = signals[signals["signal"] == 1].index
    sells = signals[signals["signal"] == -1].index

    ax.scatter(buys, df.loc[buys, "Close"], marker="^", color="green", label="Buy Signal", s=80)
    ax.scatter(sells, df.loc[sells, "Close"], marker="v", color="red", label="Sell Signal", s=80)

    ax.set_title("Preço e Indicadores SMA com Sinais de Cruzamento")
    ax.set_xlabel("Tempo")
    ax.set_ylabel("Preço")
    ax.legend()
    ax.grid(True, alpha=0.3)

    fig.tight_layout()
    plt.show()
