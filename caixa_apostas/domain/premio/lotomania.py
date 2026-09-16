"""Lotomania."""

from __future__ import annotations

from caixa_apostas.domain.premio.oficial import EstrategiaOficial, FaixaOficial


class EstrategiaLotomania(EstrategiaOficial):
    chave = "lotomania"
    nome = "Lotomania"

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        return [
            FaixaOficial("20 acertos", 20, "percentual_bruto", percentual=0.45, principal=True),
            FaixaOficial("19 acertos", 19, "percentual_bruto", percentual=0.16),
            FaixaOficial("18 acertos", 18, "percentual_bruto", percentual=0.10),
            FaixaOficial("17 acertos", 17, "percentual_bruto", percentual=0.07),
            FaixaOficial("16 acertos", 16, "percentual_bruto", percentual=0.07),
            FaixaOficial("15 acertos", 15, "percentual_bruto", percentual=0.07),
            FaixaOficial("0 acertos", 0, "percentual_bruto", percentual=0.08),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        return [
            "Prêmio bruto = 43,79% da arrecadação (cálculo reverso a partir de 20 acertos).",
            "20 acertos: 45% · 19: 16% · 18: 10%",
            "17, 16 e 15 acertos: 7% cada",
            "0 acerto: 8% (se ninguém ganha, acumula na 1ª faixa).",
        ]
