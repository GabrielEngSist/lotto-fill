"""Loteca."""

from __future__ import annotations

from caixa_apostas.domain.premio.oficial import (
    EstrategiaOficial,
    FaixaOficial,
    PCT_LOTECA,
    concurso_final_05,
)


class EstrategiaLoteca(EstrategiaOficial):
    chave = "loteca"
    nome = "Loteca"
    pct_arrecadacao = PCT_LOTECA

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        quatorze = 0.85 if concurso_final_05(concurso) else 0.70
        return [
            FaixaOficial("13 acertos", 13, "percentual_bruto", percentual=0.15),
            FaixaOficial(
                "14 acertos", 14, "percentual_bruto",
                percentual=quatorze, principal=True,
            ),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        quatorze = "85% (70% + 15% de final 0 ou 5)" if concurso_final_05(concurso) else "70%"
        return [
            "Prêmio bruto = 55% da arrecadação (cálculo reverso a partir de 14 acertos).",
            f"14 acertos: {quatorze} do prêmio bruto",
            "13 acertos: 15% do prêmio bruto",
            "Em concurso comum, 15% acumulam para final 0 ou 5.",
        ]
