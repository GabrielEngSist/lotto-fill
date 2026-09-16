"""Quina e Quina de São João."""

from __future__ import annotations

from caixa_apostas.domain.premio.oficial import (
    EstrategiaOficial,
    FaixaOficial,
    concurso_final_5,
)


class EstrategiaQuina(EstrategiaOficial):
    chave = "quina"
    nome = "Quina"

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        quina = 0.50 if concurso_final_5(concurso) else 0.35
        return [
            FaixaOficial("5 acertos", 5, "percentual_bruto", percentual=quina, principal=True),
            FaixaOficial("4 acertos", 4, "percentual_bruto", percentual=0.15),
            FaixaOficial("3 acertos", 3, "percentual_bruto", percentual=0.10),
            FaixaOficial("2 acertos", 2, "percentual_bruto", percentual=0.10),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        quina = "50% (35% + 15% de final 5)" if concurso_final_5(concurso) else "35%"
        return [
            "Prêmio bruto = 43,79% da arrecadação (cálculo reverso a partir da quina).",
            f"5 acertos: {quina} do prêmio bruto",
            "4 acertos: 15% · 3 acertos: 10% · 2 acertos: 10%",
            "Em concurso comum, 15% acumulam para final 5 e 15% para a Quina de São João.",
        ]


class EstrategiaQuinaSaoJoao(EstrategiaOficial):
    chave = "quina-sao-joao"
    nome = "Quina de São João"

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        return [
            FaixaOficial("5 acertos", 5, "percentual_bruto", percentual=0.65, principal=True),
            FaixaOficial("4 acertos", 4, "percentual_bruto", percentual=0.15),
            FaixaOficial("3 acertos", 3, "percentual_bruto", percentual=0.10),
            FaixaOficial("2 acertos", 2, "percentual_bruto", percentual=0.10),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        return [
            "Prêmio bruto = 43,79% da arrecadação (cálculo reverso a partir da quina).",
            "5 acertos: 65% do prêmio bruto",
            "4 acertos: 15% · 3 acertos: 10% · 2 acertos: 10%",
        ]
