"""Interface das estratégias de cálculo de premiação."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Any

from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.domain.premio.tipos import (
    ContextoCalculo,
    FaixaRateio,
    ResultadoCalculo,
)
from caixa_apostas.domain.modalidade import Modalidade


class EstrategiaCalculo(ABC):
    """Contrato: cada modalidade calcula o prêmio de um jogo num concurso."""

    chave: str = ""
    nome: str = ""
    especializadas: bool = False

    @abstractmethod
    def regras_texto(self, concurso: int | None = None) -> list[str]:
        """Textos das regras oficiais (ou o fallback histórico)."""

    @abstractmethod
    def aplicar_premio(
        self,
        medias: list[dict[str, Any]],
        premio: float | None,
        concurso: int | None = None,
    ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        """Aplica o prêmio atual nas faixas (ganhadores médios já vêm no histórico)."""

    @abstractmethod
    def calcular(
        self,
        concurso: int | None,
        jogo: Jogo,
        sorteadas: Sequence[int],
        *,
        modalidade: Modalidade | str | None = None,
        premio_atual: float | None = None,
        medias: Sequence[dict[str, Any]] | None = None,
        dezenas2: Sequence[int] | None = None,
        mes: int | None = None,
        time: int | None = None,
        time_nome: str | None = None,
        trevos: Sequence[int] | None = None,
        rateio: Sequence[FaixaRateio] | None = None,
        cotas: int = 1,
    ) -> ResultadoCalculo:
        """Calcula a premiação deste jogo neste concurso com as dezenas sorteadas."""

    def calcular_contexto(self, contexto: ContextoCalculo) -> ResultadoCalculo:
        return self.calcular(
            contexto.concurso,
            contexto.jogo,
            contexto.sorteadas,
            modalidade=contexto.modalidade,
            premio_atual=contexto.premio_atual,
            medias=contexto.medias,
            dezenas2=contexto.dezenas2,
            mes=contexto.mes,
            time=contexto.time,
            time_nome=contexto.time_nome,
            trevos=contexto.trevos,
            rateio=contexto.rateio,
            cotas=contexto.cotas,
        )
