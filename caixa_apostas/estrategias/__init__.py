"""Compat: estratégias moram em domain.premio."""

from caixa_apostas.domain.premio import *  # noqa: F403
from caixa_apostas.domain.premio import (
    EstrategiaCalculo,
    aplicar_regras_premio,
    estrategia_da,
    ganhadores_inteiro,
)

__all__ = [
    "EstrategiaCalculo",
    "aplicar_regras_premio",
    "estrategia_da",
    "ganhadores_inteiro",
]
