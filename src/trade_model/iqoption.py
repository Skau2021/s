from __future__ import annotations

from typing import Optional

try:
    from iqoptionapi.stable_api import IQ_Option
except ImportError:  # pragma: no cover
    IQ_Option = None


class IQOptionClient:
    def __init__(self, email: str, password: str, asset: str = "EURUSD") -> None:
        if IQ_Option is None:
            raise ImportError(
                "O pacote iqoptionapi não está instalado. Instale com: pip install iqoptionapi"
            )
        self.email = email
        self.password = password
        self.asset = asset
        self.api = IQ_Option(self.email, self.password)

    def connect(self, timeout: float = 15.0) -> None:
        status, reason = self.api.connect()
        if not status:
            raise ConnectionError(f"Falha ao conectar na IQ Option: {reason}")

        if not self.api.check_connect():
            raise ConnectionError("Conexão com a IQ Option falhou após o login.")

    def place_order(
        self,
        direction: str,
        amount: float,
        duration: int = 1,
        asset: Optional[str] = None,
    ) -> dict[str, float]:
        if asset is not None:
            self.asset = asset

        if direction.upper().startswith("ALTA"):
            order_type = "call"
        else:
            order_type = "put"

        success, order_id = self.api.buy(amount, self.asset, order_type, duration)
        if not success:
            raise RuntimeError("Não foi possível abrir a ordem na IQ Option.")

        return {
            "order_id": order_id,
            "asset": self.asset,
            "direction": direction,
            "amount": amount,
            "duration": duration,
            "order_type": order_type,
        }

    def disconnect(self) -> None:
        try:
            self.api.close()
        except Exception:
            pass
