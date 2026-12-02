# ecosdk — SDK Web3 mínimo para el ecosistema de la casa

Un SDK de Python pequeño y propio para hablar con contratos en BSC
(chainId 56) y BSC testnet (chainId 97), construido desde cero para el
ecosistema de Edson. Sustituye al fork del python-sdk de thirdweb
(archivado y deprecado desde mayo de 2024), del que conserva solo las
ideas de arquitectura: un cliente, un envoltorio genérico de contratos
y envoltorios tipados generados desde el ABI. **No contiene código de
thirdweb**: es una implementación nueva.

## Qué trae

| Pieza | Archivo | Qué hace |
|---|---|---|
| Cliente | `ecosdk/client.py` | Conexión RPC por preset (`bsc`, `bsc-testnet`) o por URL. Solo lectura por defecto. |
| Contrato genérico | `ecosdk/contract.py` | `call(fn, *args)` para lecturas y `transact(fn, *args, value=0)` para escrituras, sobre cualquier ABI. |
| ERC20 tipado | `ecosdk/erc20.py` | `name`, `symbol`, `decimals`, `total_supply`, `balance_of`, `allowance`, `transfer`, `approve` con el ABI ERC20 mínimo embebido. |
| Generador | `ecosdk/codegen.py` | Genera un envoltorio tipado desde un ABI JSON: un método por función, con su firma como docstring. |

## Regla de la casa sobre claves

El cliente **no firma salvo que se le dé firmante**, y el firmante se
crea únicamente leyendo la clave de una variable de entorno:

```python
from ecosdk import Client

client = Client.from_env("bsc-testnet")            # lee $PRIVATE_KEY
client = Client.from_env("bsc", env_var="OTRA")    # u otra variable
```

Nunca claves en archivos, nunca claves en el código.

## Uso

```python
from ecosdk import Client, ERC20, Contract

# Solo lectura, por preset o por URL RPC
client = Client("bsc-testnet")
client = Client("https://data-seed-prebsc-1-s1.binance.org:8545")
print(client.chain_id)        # 97
print(client.address)         # None (sin firmante)

# ERC20 tipado
usdf = ERC20(client, "0x25Fe114F6c311BaEf88330AcABAE7505C4A39638")
print(usdf.name(), usdf.symbol(), usdf.decimals())
print(usdf.balance_of("0x1C59F50EF273f4C940Fd184097C19aDE92433F49"))

# Contrato genérico con cualquier ABI
c = Contract(client, "0x...", "ruta/al/abi.json")
valor = c.call("algunaVista", 123)

# Escrituras (exigen Client.from_env; sin firmante lanzan SinFirmanteError)
tx = usdf.transfer("0x...", 1_000_000)
```

Generar un envoltorio tipado desde un ABI:

```console
$ python -m ecosdk.codegen abi.json MiToken salida/mi_token.py
```

Ejemplo completo de solo lectura contra testnet:

```console
$ python examples/lectura_testnet.py
```

## Lo que se ELIMINÓ del SDK de thirdweb (y por qué)

- **Claves API/secretas de thirdweb y su infraestructura alojada** (RPC
  e IPFS de thirdweb, con su cuenta y su panel): el SDK de la casa habla
  directo con el RPC que tú elijas; sin cuentas de terceros.
- **Módulos de contratos preconstruidos de thirdweb** — marketplace,
  drops y *claim conditions*, acuñación por firma (*signature minting*),
  ediciones y envoltorios específicos de NFT: la casa despliega sus
  propios contratos; basta el envoltorio genérico, el ERC20 y el
  generador.
- **Autenticador de billeteras y herramientas de árboles de Merkle**:
  fuera del alcance de un SDK de cadena mínimo.
- **Presets de redes muertas** (rinkeby, goerli, mumbai): esas testnets
  ya no existen; quedan `bsc` y `bsc-testnet`.
- **Dependencias bifurcadas** (`thirdweb-contract-wrappers`,
  `thirdweb-eth-account`) **y el pin a web3 5.x**: una sola dependencia
  en tiempo de ejecución, `web3>=6`.
- **Maquinaria de documentación y publicación** (docs, hardhat/yarn y
  el monorepo JS): innecesaria para un paquete interno.

El original pesaba 349 archivos Python y unas 325.000 líneas soldadas a
la familia de contratos de thirdweb; esto son 5 módulos y unos cientos
de líneas que solo saben hacer lo que la casa necesita.

## Instalación

```console
$ pip install -e .
```

## Licencia

El código nuevo de este repositorio es **GPLv3** (ver `LICENSE`).
El diseño se inspira en la arquitectura del python-sdk de thirdweb
(Apache-2.0), sin reutilizar su código.
