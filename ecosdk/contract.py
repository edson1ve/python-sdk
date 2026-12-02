"""Envoltorio genérico de contrato: dirección + ABI sobre un Client."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from web3 import Web3

from .client import Client, SinFirmanteError


def load_abi(abi: Any) -> list:
    """Normaliza una ABI: acepta lista, dict suelto, artefacto con clave
    ``abi`` o ruta a un archivo JSON."""
    if isinstance(abi, (str, Path)):
        return load_abi(json.loads(Path(abi).read_text(encoding="utf-8")))
    if isinstance(abi, dict):
        return abi["abi"] if "abi" in abi else [abi]
    return list(abi)


class Contract:
    """Acceso uniforme a cualquier contrato: ``call`` lee, ``transact`` escribe."""

    def __init__(self, client: Client, address: str, abi: Any):
        self.client = client
        self.address = Web3.to_checksum_address(address)
        self.abi = load_abi(abi)
        self._contract = client.w3.eth.contract(address=self.address, abi=self.abi)

    def _fn(self, fn_name: str, *args: Any):
        try:
            factory = getattr(self._contract.functions, fn_name)
        except AttributeError:
            raise AttributeError(
                f"La ABI de {self.address} no define la función {fn_name!r}"
            ) from None
        return factory(*args)

    def call(self, fn_name: str, *args: Any) -> Any:
        """Llamada de solo lectura (funciones view/pure)."""
        return self._fn(fn_name, *args).call()

    def transact(self, fn_name: str, *args: Any, value: int = 0) -> str:
        """Construye, firma y envía la transacción; devuelve el hash.

        Exige un cliente con firmante (``Client.from_env``); sin firmante
        lanza ``SinFirmanteError`` antes de tocar la red.
        """
        if not self.client.has_signer:
            raise SinFirmanteError(
                "Este cliente no tiene firmante: créalo con "
                "Client.from_env(...) para poder enviar transacciones."
            )
        fn = self._fn(fn_name, *args)
        build = getattr(fn, "build_transaction", None) or fn.buildTransaction
        tx = build({
            "from": self.client.address,
            "value": int(value),
            "nonce": self.client.w3.eth.get_transaction_count(self.client.address),
            "chainId": self.client.chain_id,
        })
        return self.client.sign_and_send(tx)
