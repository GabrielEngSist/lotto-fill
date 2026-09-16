"""Dia de Sorte."""

from __future__ import annotations

from caixa_apostas.domain.premio.oficial import EstrategiaOficial, FaixaOficial


class EstrategiaDiaDeSorte(EstrategiaOficial):
    chave = "dia-de-sorte"
    nome = "Dia de Sorte"

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        return [
            FaixaOficial("Mês da Sorte", tipo="fixo", valor_fixo=2.50, extra="mes"),
            FaixaOficial("4 acertos", 4, "fixo", valor_fixo=5.0),
            FaixaOficial("5 acertos", 5, "fixo", valor_fixo=25.0),
            FaixaOficial("6 acertos", 6, "percentual_restante", percentual=0.30),
            FaixaOficial(
                "7 acertos", 7, "percentual_restante",
                percentual=0.70, principal=True,
            ),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        return [
            "Prêmio bruto = 43,79% da arrecadação (cálculo reverso a partir de 7 acertos).",
            "Mês da Sorte: fixo R$ 2,50 (cumulativo com as demais faixas).",
            "4 acertos: fixo R$ 5,00 · 5 acertos: fixo R$ 25,00",
            "Do restante após os fixos: 70% para 7 acertos e 30% para 6 acertos.",
        ]
