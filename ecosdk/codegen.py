"""Generador de envoltorios tipados desde un ABI JSON.

Por cada función del ABI emite un método Python: las de lectura
(view/pure) delegan en ``Contract.call`` y las de escritura en
``Contract.transact``. Cada método lleva como docstring la firma
completa de la función.

Uso:  python -m ecosdk.codegen <abi.json> <ClassName> <out.py>
"""
from __future__ import annotations

import argparse
import keyword
import re
from pathlib import Path
from typing import Any

from .contract import load_abi

_HEADER = '''"""Envoltorio tipado generado por ecosdk.codegen. No editar a mano."""
from __future__ import annotations

from ecosdk.contract import Contract


'''


def _param_name(raw: str, idx: int) -> str:
    name = re.sub(r"\W", "_", raw or "")
    if not name:
        name = f"arg{idx}"
    elif name[0].isdigit():
        name = f"arg_{name}"
    if keyword.iskeyword(name):
        name += "_"
    return name


def _signature(entry: dict) -> str:
    ins = ", ".join(
        (i.get("type", "?") + " " + i.get("name", "")).strip()
        for i in entry.get("inputs", [])
    )
    outs = ", ".join(o.get("type", "?") for o in entry.get("outputs", []))
    return f"{entry['name']}({ins}) -> ({outs})"


def generate(abi: Any, class_name: str) -> str:
    """Devuelve el código fuente del módulo envoltorio para ``class_name``."""
    entries = [e for e in load_abi(abi) if e.get("type") == "function"]
    lines: list[str] = [
        _HEADER,
        f"class {class_name}(Contract):",
        f"    ABI = {entries!r}",
        "",
        "    def __init__(self, client, address):",
        "        super().__init__(client, address, self.ABI)",
        "",
    ]
    seen: dict[str, int] = {}
    for entry in entries:
        name = entry["name"]
        seen[name] = seen.get(name, 0) + 1
        method = name if seen[name] == 1 else f"{name}_{seen[name]}"
        params = [_param_name(i.get("name", ""), n)
                  for n, i in enumerate(entry.get("inputs", []))]
        args = ", ".join(params)
        sig = f"def {method}(self{', ' + args if args else ''})"
        call_args = ", ".join([f'"{name}"', *params])
        lines.append(f"    {sig}:")
        lines.append(f'        """{_signature(entry)}"""')
        if entry.get("stateMutability") in ("view", "pure"):
            lines.append(f"        return self.call({call_args})")
        else:
            lines.append(f"        return self.transact({call_args})")
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="ecosdk.codegen",
        description="Genera un envoltorio tipado desde un ABI JSON.")
    parser.add_argument("abi", help="Ruta al ABI JSON")
    parser.add_argument("class_name", help="Nombre de la clase a generar")
    parser.add_argument("out", help="Ruta del .py de salida")
    args = parser.parse_args(argv)
    src = generate(args.abi, args.class_name)
    Path(args.out).write_text(src, encoding="utf-8")
    print(f"Escrito {args.out}: clase {args.class_name}, "
          f"{src.count(chr(10)) + 1} líneas.")


if __name__ == "__main__":
    main()
