"""Estratégias de cálculo de premiação, uma por modalidade."""

from __future__ import annotations

from typing import Any

from caixa_apostas.domain.premio.base import BaseEstrategia
from caixa_apostas.domain.premio.comum import ganhadores_inteiro
from caixa_apostas.domain.premio.diadesorte import EstrategiaDiaDeSorte
from caixa_apostas.domain.premio.duplasena import EstrategiaDuplaSena
from caixa_apostas.domain.premio.interface import EstrategiaCalculo
from caixa_apostas.domain.premio.loteca import EstrategiaLoteca
from caixa_apostas.domain.premio.lotofacil import (
    EstrategiaLotofacil,
    EstrategiaLotofacilIndependencia,
)
from caixa_apostas.domain.premio.lotomania import EstrategiaLotomania
from caixa_apostas.domain.premio.maismilionaria import EstrategiaMaisMilionaria
from caixa_apostas.domain.premio.megasena import (
    EstrategiaMegaDaVirada,
    EstrategiaMegaSena,
)
from caixa_apostas.domain.premio.quina import (
    EstrategiaQuina,
    EstrategiaQuinaSaoJoao,
)
from caixa_apostas.domain.premio.supersete import EstrategiaSuperSete
from caixa_apostas.domain.premio.timemania import EstrategiaTimemania
from caixa_apostas.domain.premio.tipos import ContextoCalculo, ResultadoCalculo
from caixa_apostas.domain.modalidade import Modalidade

_ESTRATEGIAS: dict[str, EstrategiaCalculo] = {
    "lotofacil": EstrategiaLotofacil(),
    "lotofacil-independencia": EstrategiaLotofacilIndependencia(),
    "mega-sena": EstrategiaMegaSena(),
    "mega-da-virada": EstrategiaMegaDaVirada(),
    "quina": EstrategiaQuina(),
    "quina-sao-joao": EstrategiaQuinaSaoJoao(),
    "lotomania": EstrategiaLotomania(),
    "dupla-sena": EstrategiaDuplaSena(),
    "dia-de-sorte": EstrategiaDiaDeSorte(),
    "timemania": EstrategiaTimemania(),
    "mais-milionaria": EstrategiaMaisMilionaria(),
    "super-sete": EstrategiaSuperSete(),
    "loteca": EstrategiaLoteca(),
}


def estrategia_da(modalidade: Modalidade | str | None) -> EstrategiaCalculo:
    chave = modalidade.chave if isinstance(modalidade, Modalidade) else str(
        modalidade or "")
    return _ESTRATEGIAS.get(chave) or BaseEstrategia()


def aplicar_regras_premio(
    medias: list[dict[str, Any]],
    premio: float | None,
    modalidade: Modalidade | str | None = None,
    concurso: int | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    return estrategia_da(modalidade).aplicar_premio(medias, premio, concurso)


__all__ = [
    "ContextoCalculo",
    "EstrategiaCalculo",
    "ResultadoCalculo",
    "aplicar_regras_premio",
    "estrategia_da",
    "ganhadores_inteiro",
]
