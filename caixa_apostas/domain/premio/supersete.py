"""Super Sete."""

from __future__ import annotations

from caixa_apostas.domain.premio.oficial import EstrategiaOficial, FaixaOficial


class EstrategiaSuperSete(EstrategiaOficial):
    chave = "super-sete"
    nome = "Super Sete"

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        return [
            FaixaOficial("3 acertos", 3, "fixo", valor_fixo=6.0),
            FaixaOficial("4 acertos", 4, "percentual_restante", percentual=0.15),
            FaixaOficial("5 acertos", 5, "percentual_restante", percentual=0.15),
            FaixaOficial("6 acertos", 6, "percentual_restante", percentual=0.15),
            FaixaOficial(
                "7 acertos", 7, "percentual_restante",
                percentual=0.55, principal=True,
            ),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        return [
            "Prêmio bruto = 43,79% da arrecadação (cálculo reverso a partir de 7 colunas).",
            "3 acertos: fixo R$ 6,00",
            "Do restante após o fixo: 55% para 7 colunas, 15% para 6, 15% para 5 e 15% para 4.",
        ]
