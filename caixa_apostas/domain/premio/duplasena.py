"""Dupla Sena."""

from __future__ import annotations

from caixa_apostas.domain.premio.oficial import EstrategiaOficial, FaixaOficial


class EstrategiaDuplaSena(EstrategiaOficial):
    chave = "dupla-sena"
    nome = "Dupla Sena"

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        return [
            FaixaOficial("6 acertos", 6, "percentual_bruto", percentual=0.30, principal=True),
            FaixaOficial("5 acertos", 5, "percentual_bruto", percentual=0.10),
            FaixaOficial("4 acertos", 4, "percentual_bruto", percentual=0.08),
            FaixaOficial("3 acertos", 3, "percentual_bruto", percentual=0.04),
            FaixaOficial(
                "6 acertos (2º sorteio)", 6, "percentual_bruto",
                percentual=0.11, extra="segundo",
            ),
            FaixaOficial(
                "5 acertos (2º sorteio)", 5, "percentual_bruto",
                percentual=0.09, extra="segundo",
            ),
            FaixaOficial(
                "4 acertos (2º sorteio)", 4, "percentual_bruto",
                percentual=0.08, extra="segundo",
            ),
            FaixaOficial(
                "3 acertos (2º sorteio)", 3, "percentual_bruto",
                percentual=0.04, extra="segundo",
            ),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        return [
            "Prêmio bruto = 43,79% da arrecadação (cálculo reverso a partir de 6 acertos do 1º sorteio).",
            "1º sorteio: 6 acertos 30% · 5: 10% · 4: 8% · 3: 4%",
            "2º sorteio: 6 acertos 11% · 5: 9% · 4: 8% · 3: 4%",
            "16% acumulam para a 1ª faixa do concurso especial de Páscoa.",
        ]
