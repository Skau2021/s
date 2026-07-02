from __future__ import annotations

import argparse
from pathlib import Path

from trade_model.data import load_data
from trade_model.features import add_technical_indicators, build_features, create_target
from trade_model.iqoption import IQOptionClient
from trade_model.model import predict_next_candle, train_and_evaluate
from trade_model.plots import plot_price_and_indicators
from trade_model.signals import generate_signals
from trade_model.web import create_app


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Treina um modelo de RandomForest para prever direção da próxima vela em dados M1."
    )
    parser.add_argument(
        "--csv",
        help="Caminho para o arquivo CSV com colunas Open, High, Low, Close, Volume.",
        default=None,
    )
    parser.add_argument(
        "--dummy",
        action="store_true",
        help="Gerar dados fictícios em vez de carregar um CSV.",
    )
    parser.add_argument(
        "--periods",
        type=int,
        default=5000,
        help="Número de períodos para gerar dados fictícios.",
    )
    parser.add_argument(
        "--stake",
        type=float,
        default=100.0,
        help="Valor monetário a ser colocado no trade (em reais ou outra moeda).",
    )
    parser.add_argument(
        "--take-profit-pct",
        type=float,
        default=1.5,
        help="Meta de lucro em percentual sobre o valor investido.",
    )
    parser.add_argument(
        "--stop-loss-pct",
        type=float,
        default=1.0,
        help="Limite de perda em percentual sobre o valor investido.",
    )
    parser.add_argument(
        "--plot",
        action="store_true",
        help="Mostrar gráfico de preços, SMAs e sinais de compra/venda.",
    )
    parser.add_argument(
        "--iqoption",
        action="store_true",
        help="Enviar ordem automaticamente para a IQ Option.",
    )
    parser.add_argument(
        "--iqemail",
        type=str,
        default=None,
        help="E-mail da conta IQ Option.",
    )
    parser.add_argument(
        "--iqpassword",
        type=str,
        default=None,
        help="Senha da conta IQ Option.",
    )
    parser.add_argument(
        "--iqasset",
        type=str,
        default="EURUSD",
        help="Ativo usado para a ordem IQ Option.",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=1,
        help="Duração em minutos da operação na IQ Option.",
    )
    parser.add_argument(
        "--web",
        action="store_true",
        help="Iniciar interface web de login e dashboard.",
    )
    parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="Host para rodar o servidor web.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=5000,
        help="Porta para rodar o servidor web.",
    )
    parser.add_argument(
        "--google-client-id",
        type=str,
        default=None,
        help="Client ID do Google OAuth para login com Gmail.",
    )
    parser.add_argument(
        "--google-client-secret",
        type=str,
        default=None,
        help="Client Secret do Google OAuth para login com Gmail.",
    )
    return parser.parse_args()


def build_trade_plan(
    entry_price: float,
    direction: str,
    stake: float,
    take_profit_pct: float,
    stop_loss_pct: float,
) -> dict[str, float]:
    if direction == "ALTA (COMPRA)":
        target_price = entry_price * (1 + take_profit_pct / 100)
        stop_price = entry_price * (1 - stop_loss_pct / 100)
    else:
        target_price = entry_price * (1 - take_profit_pct / 100)
        stop_price = entry_price * (1 + stop_loss_pct / 100)

    return {
        "direction": direction,
        "entry_price": entry_price,
        "stake": stake,
        "take_profit_pct": take_profit_pct,
        "stop_loss_pct": stop_loss_pct,
        "profit_value": stake * take_profit_pct / 100,
        "loss_value": stake * stop_loss_pct / 100,
        "target_price": target_price,
        "stop_price": stop_price,
    }


def print_trade_plan(trade_plan: dict[str, float]) -> None:
    print("\n--- PLANO DE TRADE ---")
    print(f"Direção: {trade_plan['direction']}")
    print(f"Valor a ser colocado: {trade_plan['stake']:.2f}")
    print(f"Meta de lucro: {trade_plan['take_profit_pct']:.2f}% -> {trade_plan['profit_value']:.2f}")
    print(f"Limite de perda: {trade_plan['stop_loss_pct']:.2f}% -> {trade_plan['loss_value']:.2f}")
    print(f"Preço de entrada: {trade_plan['entry_price']:.6f}")
    print(f"Preço alvo: {trade_plan['target_price']:.6f}")
    print(f"Preço stop-loss: {trade_plan['stop_price']:.6f}")


def main() -> None:
    args = parse_args()
    csv_path = None if args.dummy else args.csv

    df = load_data(Path(csv_path) if csv_path else None, periods=args.periods)
    df = add_technical_indicators(df)
    df = create_target(df)

    X, y = build_features(df)
    model, X_test, y_test = train_and_evaluate(X, y)

    prediction = predict_next_candle(model, X)
    print(f"\nPrevisão para a próxima vela com base na última amostra: {prediction}")

    last_price = X["Close"].iloc[-1]
    trade_plan = build_trade_plan(
        entry_price=last_price,
        direction=prediction,
        stake=args.stake,
        take_profit_pct=args.take_profit_pct,
        stop_loss_pct=args.stop_loss_pct,
    )
    print_trade_plan(trade_plan)

    if args.iqoption:
        if not args.iqemail or not args.iqpassword:
            raise ValueError("Para usar --iqoption, informe --iqemail e --iqpassword.")

        client = IQOptionClient(args.iqemail, args.iqpassword, asset=args.iqasset)
        client.connect()
        order = client.place_order(
            direction=prediction,
            amount=args.stake,
            duration=args.duration,
            asset=args.iqasset,
        )
        client.disconnect()

        print("\n--- ORDEM IQ OPTION ENVIADA ---")
        print(f"ID da ordem: {order['order_id']}")
        print(f"Ativo: {order['asset']}")
        print(f"Tipo: {order['order_type']}")
        print(f"Valor: {order['amount']:.2f}")
        print(f"Duração: {order['duration']} min")

    if args.plot:
        signals = generate_signals(df)
        plot_price_and_indicators(df, signals)

    if args.web:
        app = create_app(
            google_client_id=args.google_client_id,
            google_client_secret=args.google_client_secret,
        )
        app.run(host=args.host, port=args.port)
