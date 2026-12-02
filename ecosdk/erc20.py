"""Envoltorio tipado ERC20 sobre el envoltorio genérico."""
from __future__ import annotations

from web3 import Web3

from .client import Client
from .contract import Contract

# ABI mínima estándar ERC20 (lecturas + transfer/approve)
ERC20_ABI: list[dict] = [
    {"name": "name", "type": "function", "stateMutability": "view",
     "inputs": [], "outputs": [{"name": "", "type": "string"}]},
    {"name": "symbol", "type": "function", "stateMutability": "view",
     "inputs": [], "outputs": [{"name": "", "type": "string"}]},
    {"name": "decimals", "type": "function", "stateMutability": "view",
     "inputs": [], "outputs": [{"name": "", "type": "uint8"}]},
    {"name": "totalSupply", "type": "function", "stateMutability": "view",
     "inputs": [], "outputs": [{"name": "", "type": "uint256"}]},
    {"name": "balanceOf", "type": "function", "stateMutability": "view",
     "inputs": [{"name": "account", "type": "address"}],
     "outputs": [{"name": "", "type": "uint256"}]},
    {"name": "allowance", "type": "function", "stateMutability": "view",
     "inputs": [{"name": "owner", "type": "address"},
                {"name": "spender", "type": "address"}],
     "outputs": [{"name": "", "type": "uint256"}]},
    {"name": "transfer", "type": "function", "stateMutability": "nonpayable",
     "inputs": [{"name": "to", "type": "address"},
                {"name": "amount", "type": "uint256"}],
     "outputs": [{"name": "", "type": "bool"}]},
    {"name": "approve", "type": "function", "stateMutability": "nonpayable",
     "inputs": [{"name": "spender", "type": "address"},
                {"name": "amount", "type": "uint256"}],
     "outputs": [{"name": "", "type": "bool"}]},
]


class ERC20(Contract):
    """Token ERC20 con métodos con nombre y tipos."""

    def __init__(self, client: Client, address: str):
        super().__init__(client, address, ERC20_ABI)

    # -- lecturas ------------------------------------------------------
    def name(self) -> str:
        return self.call("name")

    def symbol(self) -> str:
        return self.call("symbol")

    def decimals(self) -> int:
        return self.call("decimals")

    def total_supply(self) -> int:
        return self.call("totalSupply")

    def balance_of(self, account: str) -> int:
        return self.call("balanceOf", Web3.to_checksum_address(account))

    def allowance(self, owner: str, spender: str) -> int:
        return self.call(
            "allowance",
            Web3.to_checksum_address(owner),
            Web3.to_checksum_address(spender),
        )

    # -- escrituras (exigen firmante) ----------------------------------
    def transfer(self, to: str, amount: int) -> str:
        return self.transact("transfer", Web3.to_checksum_address(to), int(amount))

    def approve(self, spender: str, amount: int) -> str:
        return self.transact("approve", Web3.to_checksum_address(spender), int(amount))
