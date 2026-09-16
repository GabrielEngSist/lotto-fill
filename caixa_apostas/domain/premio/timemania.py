"""Timemania."""

from __future__ import annotations

from caixa_apostas.domain.premio.oficial import (
    EstrategiaOficial,
    FaixaOficial,
    PCT_TIMEMANIA,
    concurso_final_05,
)


class EstrategiaTimemania(EstrategiaOficial):
    chave = "timemania"
    nome = "Timemania"
    pct_arrecadacao = PCT_TIMEMANIA

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        sete = 0.60 if concurso_final_05(concurso) else 0.50
        return [
            FaixaOficial("Time do Coração", tipo="fixo", valor_fixo=8.50, extra="time"),
            FaixaOficial("3 acertos", 3, "fixo", valor_fixo=3.50),
            FaixaOficial("4 acertos", 4, "fixo", valor_fixo=10.50),
            FaixaOficial("5 acertos", 5, "percentual_restante", percentual=0.20),
            FaixaOficial("6 acertos", 6, "percentual_restante", percentual=0.20),
            FaixaOficial(
                "7 acertos", 7, "percentual_restante",
                percentual=sete, principal=True,
            ),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        sete = "60% (50% + 10% de final 0 ou 5)" if concurso_final_05(concurso) else "50%"
        return [
            "Prêmio bruto = 50% da arrecadação (cálculo reverso a partir de 7 acertos).",
            "Time do Coração: fixo R$ 8,50 · 3 acertos: R$ 3,50 · 4 acertos: R$ 10,50",
            f"Do restante após os fixos: {sete} para 7 acertos, 20% para 6 e 20% para 5.",
            "Em concurso comum, 10% do restante acumulam para final 0 ou 5.",
        ]
