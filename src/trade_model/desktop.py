from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from trade_model.cli import build_trade_plan
from trade_model.data import load_data
from trade_model.features import add_technical_indicators, build_features, create_target
from trade_model.model import predict_next_candle, train_and_evaluate
from trade_model.plots import plot_price_and_indicators


def run_tradeflow(stake: float, take_profit_pct: float, stop_loss_pct: float, periods: int = 5000) -> str:
    df = load_data(None, periods=periods)
    df = add_technical_indicators(df)
    df = create_target(df)
    X, y = build_features(df)
    model, X_test, y_test = train_and_evaluate(X, y)
    prediction = predict_next_candle(model, X)
    last_price = X["Close"].iloc[-1]
    trade_plan = build_trade_plan(
        entry_price=last_price,
        direction=prediction,
        stake=stake,
        take_profit_pct=take_profit_pct,
        stop_loss_pct=stop_loss_pct,
    )
    result = (
        f"Previsão: {prediction}\n"
        f"Preço atual: {last_price:.6f}\n"
        f"Meta de lucro: {trade_plan['profit_value']:.2f}\n"
        f"Limite de perda: {trade_plan['loss_value']:.2f}\n"
        f"Preço alvo: {trade_plan['target_price']:.6f}\n"
        f"Preço stop-loss: {trade_plan['stop_price']:.6f}\n"
        f"Acurácia de teste: {model.score(X_test, y_test):.2%}\n"
    )
    return result


class TradeiaDesktopApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Tradeia Desktop")
        self.root.geometry("780x520")
        self.root.minsize(720, 500)
        self.style = ttk.Style(self.root)
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#121b2b")
        self.style.configure("TLabel", background="#121b2b", foreground="#f8fafc")
        self.style.configure("TButton", background="#2563eb", foreground="#ffffff", font=(None, 10, "bold"))
        self.style.configure("Card.TFrame", background="#1e293b")
        self.style.configure("Header.TLabel", font=(None, 20, "bold"))
        self.style.configure("Small.TLabel", font=(None, 10))

        self.frames: dict[str, ttk.Frame] = {}
        self._build_frames()
        self.show_frame("home")

    def _build_frames(self) -> None:
        container = ttk.Frame(self.root, padding=16)
        container.pack(fill="both", expand=True)

        for name in ("home", "trade", "about"):
            frame = ttk.Frame(container)
            self.frames[name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self._build_home(self.frames["home"])
        self._build_trade(self.frames["trade"])
        self._build_about(self.frames["about"])

    def show_frame(self, name: str) -> None:
        frame = self.frames[name]
        frame.tkraise()

    def _build_home(self, parent: ttk.Frame) -> None:
        card = ttk.Frame(parent, style="Card.TFrame", padding=24)
        card.pack(fill="both", expand=True)

        ttk.Label(card, text="Tradeia Desktop", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            card,
            text="Uma interface de trading no estilo de app móvel para o seu computador.",
            style="Small.TLabel",
            wraplength=700,
        ).pack(anchor="w", pady=(8, 20))

        buttons = ttk.Frame(card)
        buttons.pack(fill="x", pady=12)

        ttk.Button(buttons, text="Abrir Trade", command=lambda: self.show_frame("trade")).grid(row=0, column=0, padx=6)
        ttk.Button(buttons, text="Sobre", command=lambda: self.show_frame("about")).grid(row=0, column=1, padx=6)
        ttk.Button(buttons, text="Gerar APK-like", command=self._show_instruction).grid(row=0, column=2, padx=6)

        ttk.Label(card, text="Navegue com o menu acima para executar previsões, ver planos de trade e simular o estilo de um app móvel.", wraplength=700, style="Small.TLabel").pack(anchor="w", pady=(16, 0))

    def _build_trade(self, parent: ttk.Frame) -> None:
        card = ttk.Frame(parent, style="Card.TFrame", padding=20)
        card.pack(fill="both", expand=True)

        title = ttk.Label(card, text="Executar Trade", style="Header.TLabel")
        title.pack(anchor="w")

        form = ttk.Frame(card)
        form.pack(fill="x", pady=(14, 0))

        self.stake_var = tk.DoubleVar(value=100.0)
        self.take_profit_var = tk.DoubleVar(value=1.5)
        self.stop_loss_var = tk.DoubleVar(value=1.0)
        self.periods_var = tk.IntVar(value=5000)

        self._build_field(form, "Stake (R$)", self.stake_var)
        self._build_field(form, "Take Profit (%)", self.take_profit_var)
        self._build_field(form, "Stop Loss (%)", self.stop_loss_var)
        self._build_field(form, "Períodos", self.periods_var)

        ttk.Button(card, text="Executar Modelo", command=self._on_run).pack(anchor="w", pady=(12, 0))
        self.result_box = tk.Text(card, height=10, wrap="word", bg="#0f172a", fg="#f8fafc", bd=0, padx=12, pady=12)
        self.result_box.pack(fill="both", expand=True, pady=(14, 0))

        footer = ttk.Frame(card)
        footer.pack(fill="x", pady=(8, 0))
        ttk.Button(footer, text="Voltar", command=lambda: self.show_frame("home")).pack(side="left")
        ttk.Button(footer, text="Ver Gráfico", command=self._on_plot).pack(side="right")

    def _build_about(self, parent: ttk.Frame) -> None:
        card = ttk.Frame(parent, style="Card.TFrame", padding=24)
        card.pack(fill="both", expand=True)

        ttk.Label(card, text="Sobre o Tradeia Desktop", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            card,
            text=(
                "Tradeia Desktop traz as mesmas áreas de navegação de um app móvel para seu computador, "
                "com botões grandes, cards de conteúdo e execução de modelo integrada."
            ),
            style="Small.TLabel",
            wraplength=700,
        ).pack(anchor="w", pady=(10, 0))

        ttk.Label(card, text="Use o botão Voltar para retornar à tela inicial.", style="Small.TLabel", wraplength=700).pack(anchor="w", pady=(14, 0))
        ttk.Button(card, text="Voltar", command=lambda: self.show_frame("home")).pack(anchor="w", pady=(20, 0))

    def _build_field(self, parent: ttk.Frame, label: str, variable: tk.Variable) -> None:
        frame = ttk.Frame(parent, style="Card.TFrame")
        frame.pack(fill="x", pady=6)
        ttk.Label(frame, text=label, style="Small.TLabel").pack(anchor="w")
        entry = ttk.Entry(frame, textvariable=variable)
        entry.pack(fill="x", pady=4)

    def _on_run(self) -> None:
        try:
            result = run_tradeflow(
                stake=self.stake_var.get(),
                take_profit_pct=self.take_profit_var.get(),
                stop_loss_pct=self.stop_loss_var.get(),
                periods=self.periods_var.get(),
            )
            self.result_box.delete("1.0", tk.END)
            self.result_box.insert(tk.END, result)
        except Exception as error:
            messagebox.showerror("Erro", str(error))

    def _on_plot(self) -> None:
        try:
            df = load_data(None, periods=self.periods_var.get())
            df = add_technical_indicators(df)
            signals = []
            plot_price_and_indicators(df, signals)
        except Exception as error:
            messagebox.showerror("Erro", str(error))

    def _show_instruction(self) -> None:
        messagebox.showinfo(
            "Instruções",
            "O app desktop imita um layout móvel e pode ser empacotado usando PyInstaller. "
            "Execute \"./build_executable.sh\" para criar um aplicativo executável no Linux."
        )

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    app = TradeiaDesktopApp()
    app.run()
