#!/usr/bin/env python3
"""Abre o Lotto Fill no navegador."""

import sys
import traceback


def _falhou(msg: str, codigo: int = 1) -> int:
    print(msg, file=sys.stderr, flush=True)
    return codigo


if __name__ == "__main__":
    try:
        from caixa_apostas.web import main
    except Exception:
        raise SystemExit(_falhou(
            "Não consegui iniciar o Lotto Fill.\n"
            "Na pasta do projeto rode ./install.sh (Windows: install.bat).\n\n"
            + traceback.format_exc()
        ))
    try:
        main()
    except Exception:
        raise SystemExit(_falhou(traceback.format_exc()))
