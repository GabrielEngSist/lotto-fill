"""Mega-Sena e Mega da Virada."""

from __future__ import annotations

from caixa_apostas.domain.premio.oficial import (
    EstrategiaOficial,
    FaixaOficial,
    concurso_final_05,
)


class EstrategiaMegaSena(EstrategiaOficial):
    chave = "mega-sena"
    nome = "Mega-Sena"

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        sena = 0.62 if concurso_final_05(concurso) else 0.40
        return [
            FaixaOficial("6 acertos", 6, "percentual_bruto", percentual=sena, principal=True),
            FaixaOficial("5 acertos", 5, "percentual_bruto", percentual=0.13),
            FaixaOficial("4 acertos", 4, "percentual_bruto", percentual=0.15),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        sena = "62% (40% + 22% de final 0 ou 5)" if concurso_final_05(concurso) else "40%"
        return [
            "Prêmio bruto = 43,79% da arrecadação (cálculo reverso a partir da sena).",
            f"6 acertos (sena): {sena} do prêmio bruto",
            "5 acertos (quina): 13% do prêmio bruto",
            "4 acertos (quadra): 15% do prêmio bruto",
            "Em concurso comum, 22% acumulam para final 0 ou 5 e 10% para a Mega da Virada.",
        ]


class EstrategiaMegaDaVirada(EstrategiaOficial):
    chave = "mega-da-virada"
    nome = "Mega da Virada"

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        return [
            FaixaOficial("6 acertos", 6, "percentual_bruto", percentual=0.90, principal=True),
            FaixaOficial("5 acertos", 5, "percentual_bruto", percentual=0.05),
            FaixaOficial("4 acertos", 4, "percentual_bruto", percentual=0.05),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        return [
            "Prêmio bruto = 43,79% da arrecadação (cálculo reverso a partir da sena).",
            "6 acertos: 90% do prêmio bruto",
            "5 acertos: 5% do prêmio bruto",
            "4 acertos: 5% do prêmio bruto",
            "Não acumula: se ninguém faz a sena, o valor desce para a quina e depois a quadra.",
        ]
