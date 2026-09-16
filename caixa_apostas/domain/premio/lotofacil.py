"""Lotofácil e Lotofácil da Independência."""

from __future__ import annotations

from caixa_apostas.domain.premio.comum import concurso_final_0
from caixa_apostas.domain.premio.oficial import EstrategiaOficial, FaixaOficial


class EstrategiaLotofacil(EstrategiaOficial):
    chave = "lotofacil"
    nome = "Lotofácil"

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        pct_15 = 0.72 if concurso_final_0(concurso) else 0.62
        return [
            FaixaOficial("11 acertos", 11, "fixo", valor_fixo=7.0),
            FaixaOficial("12 acertos", 12, "fixo", valor_fixo=14.0),
            FaixaOficial("13 acertos", 13, "fixo", valor_fixo=35.0),
            FaixaOficial("14 acertos", 14, "percentual_restante", percentual=0.13),
            FaixaOficial(
                "15 acertos", 15, "percentual_restante",
                percentual=pct_15, principal=True,
            ),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        pct_15 = 72 if concurso_final_0(concurso) else 62
        return [
            "Prêmio bruto = 43,79% da arrecadação (cálculo reverso a partir da 1ª faixa).",
            "11 acertos: fixo R$ 7,00",
            "12 acertos: fixo R$ 14,00",
            "13 acertos: fixo R$ 35,00",
            "Do restante após os fixos: 13% para 14 acertos.",
            f"Do restante: {pct_15}% para 15 acertos"
            + (" (concurso de final 0)." if concurso_final_0(concurso) else "."),
            "Em concurso comum, 10% do restante acumulam para final 0 e 15% para a Independência.",
            "Ganhadores: média dos últimos N concursos, arredondada para baixo.",
        ]


class EstrategiaLotofacilIndependencia(EstrategiaLotofacil):
    chave = "lotofacil-independencia"
    nome = "Lotofácil da Independência"

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        return [
            FaixaOficial("11 acertos", 11, "fixo", valor_fixo=7.0),
            FaixaOficial("12 acertos", 12, "fixo", valor_fixo=14.0),
            FaixaOficial("13 acertos", 13, "fixo", valor_fixo=35.0),
            FaixaOficial("14 acertos", 14, "percentual_restante", percentual=0.13),
            FaixaOficial(
                "15 acertos", 15, "percentual_restante",
                percentual=0.87, principal=True,
            ),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        return [
            "Prêmio bruto = 43,79% da arrecadação (cálculo reverso a partir da 1ª faixa).",
            "11 acertos: fixo R$ 7,00 · 12: R$ 14,00 · 13: R$ 35,00",
            "Do restante após os fixos: 87% para 15 acertos e 13% para 14 acertos.",
            "A 1ª faixa também recebe os acumulados de final 0 e da Independência.",
        ]
