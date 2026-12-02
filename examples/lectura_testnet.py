"""Demo de SOLO LECTURA contra BSC testnet (chainId 97).

Lee dos tokens fiduciarios del ecosistema con el envoltorio ERC20
tipado y luego demuestra el generador: crea un envoltorio desde el ABI
ERC20 embebido, lo importa y hace una lectura a través de la clase
generada. No firma ni envía nada: el cliente no tiene firmante.
"""
from __future__ import annotations

import importlib.util
import tempfile
from pathlib import Path

from ecosdk import Client, ERC20
from ecosdk.codegen import generate
from ecosdk.erc20 import ERC20_ABI

RPC = "https://data-seed-prebsc-1-s1.binance.org:8545"
CREADOR = "0x1C59F50EF273f4C940Fd184097C19aDE92433F49"
TOKENS = [
    ("USD_f", "0x25Fe114F6c311BaEf88330AcABAE7505C4A39638"),
    ("GOLDVE", "0xAe8B1A78C2dA41fa76083f276eAb8747bBC602de"),
]


def humano(raw: int, decimales: int) -> str:
    return f"{raw / (10 ** decimales):,.6f}".rstrip("0").rstrip(".")


def main() -> None:
    client = Client(RPC)
    print(f"RPC: {RPC}")
    print(f"chainId: {client.chain_id} | firmante: {client.address} "
          f"(None = solo lectura)")

    for etiqueta, direccion in TOKENS:
        token = ERC20(client, direccion)
        decimales = token.decimals()
        total = token.total_supply()
        saldo = token.balance_of(CREADOR)
        print(f"\n[{etiqueta}] {direccion}")
        print(f"  nombre:       {token.name()}")
        print(f"  símbolo:      {token.symbol()}")
        print(f"  decimales:    {decimales}")
        print(f"  totalSupply:  {total}  ({humano(total, decimales)})")
        print(f"  saldo creador: {saldo}  ({humano(saldo, decimales)})")

    # Demostración del generador de envoltorios
    with tempfile.TemporaryDirectory() as td:
        salida = Path(td) / "usd_f_generado.py"
        salida.write_text(generate(ERC20_ABI, "USDFGenerado"),
                          encoding="utf-8")
        spec = importlib.util.spec_from_file_location("usd_f_generado", salida)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        generado = modulo.USDFGenerado(client, TOKENS[0][1])
        print("\n[codegen] clase generada USDFGenerado sobre USD_f:")
        print(f"  symbol()      -> {generado.symbol()}")
        print(f"  totalSupply() -> {generado.totalSupply()}")
        print(f"  balanceOf(creador) -> {generado.balanceOf(CREADOR)}")


if __name__ == "__main__":
    main()
