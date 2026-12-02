"""ecosdk — SDK Web3 mínimo en Python para el ecosistema de la casa.

Tres piezas y nada más: un cliente RPC con firmante opcional desde el
entorno, un envoltorio genérico de contratos, un ERC20 tipado y un
generador de envoltorios desde ABI.
"""
from .client import Client, SinFirmanteError
from .contract import Contract
from .erc20 import ERC20

__version__ = "0.1.0"
__all__ = ["Client", "Contract", "ERC20", "SinFirmanteError", "__version__"]
