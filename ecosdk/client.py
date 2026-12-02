"""Cliente de conexión: RPC + firmante opcional leído SOLO del entorno."""
from __future__ import annotations

import os

from web3 import Web3

try:  # web3.py v6/v7: alias clásico
    _HTTPProvider = Web3.HTTPProvider
except AttributeError:  # pragma: no cover - rutas nuevas de proveedores
    from web3.providers.rpc import HTTPProvider as _HTTPProvider


class SinFirmanteError(RuntimeError):
    """Se intentó firmar/enviar con un cliente de solo lectura."""


# Presets de cadena: nombre -> (chain_id, RPC público por defecto)
PRESETS: dict[str, tuple[int, str]] = {
    "bsc": (56, "https://bsc-dataseed.binance.org"),
    "bsc-testnet": (97, "https://data-seed-prebsc-1-s1.binance.org:8545"),
}


class Client:
    """Punto de entrada del SDK.

    Por defecto es de SOLO LECTURA: no puede firmar ni enviar. Solo
    firma si se construye con ``from_env``, que lee la clave privada de
    una variable de entorno (nunca de archivos ni del código).
    """

    def __init__(self, rpc_or_preset: str = "bsc-testnet",
                 private_key: str | None = None):
        if rpc_or_preset in PRESETS:
            self.expected_chain_id, rpc_url = PRESETS[rpc_or_preset]
        elif rpc_or_preset.startswith(("http://", "https://")):
            self.expected_chain_id, rpc_url = None, rpc_or_preset
        else:
            raise ValueError(
                f"Destino desconocido: {rpc_or_preset!r}. Usa un preset "
                f"{sorted(PRESETS)} o una URL RPC http(s)."
            )
        self.rpc_url = rpc_url
        self.w3 = Web3(_HTTPProvider(rpc_url))
        self._account = (
            self.w3.eth.account.from_key(private_key) if private_key else None
        )

    @classmethod
    def from_env(cls, rpc_or_preset: str = "bsc-testnet",
                 env_var: str = "PRIVATE_KEY") -> "Client":
        """Cliente con firmante: la clave se lee SOLO de ``env_var``."""
        key = os.environ.get(env_var)
        if not key:
            raise RuntimeError(
                f"La variable de entorno {env_var} no está definida o está vacía."
            )
        return cls(rpc_or_preset, private_key=key)

    @property
    def chain_id(self) -> int:
        """chainId real reportado por el nodo."""
        return self.w3.eth.chain_id

    @property
    def address(self) -> str | None:
        """Dirección del firmante, o None si el cliente es de solo lectura."""
        return self._account.address if self._account else None

    @property
    def has_signer(self) -> bool:
        return self._account is not None

    def sign_and_send(self, tx: dict) -> str:
        """Firma una transacción construida y la envía; devuelve el hash."""
        if self._account is None:
            raise SinFirmanteError(
                "Este cliente es de solo lectura: créalo con "
                "Client.from_env(...) para poder firmar."
            )
        signed = self.w3.eth.account.sign_transaction(tx, self._account.key)
        raw = getattr(signed, "raw_transaction", None)
        if raw is None:  # eth-account antiguos
            raw = signed.rawTransaction
        tx_hash = self.w3.eth.send_raw_transaction(raw)
        h = tx_hash.hex()
        return h if h.startswith("0x") else "0x" + h
