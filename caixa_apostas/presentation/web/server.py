"""Ponto de entrada HTTP: FastAPI (uvicorn)."""

from caixa_apostas.presentation.api.app import app, controle, main

__all__ = ["app", "controle", "main"]

if __name__ == "__main__":
    main()
