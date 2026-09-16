"""+Milionária."""

from __future__ import annotations

from caixa_apostas.domain.premio.oficial import EstrategiaOficial, FaixaOficial


class EstrategiaMaisMilionaria(EstrategiaOficial):
    chave = "mais-milionaria"
    nome = "+Milionária"
    pct_reserva = 0.05

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        return [
            FaixaOficial(
                "2 acertos + 1 trevo", 2, "fixo",
                valor_fixo=6.0, extra="1 trevo",
            ),
            FaixaOficial(
                "2 acertos + 2 trevos", 2, "fixo",
                valor_fixo=12.0, extra="2 trevos",
            ),
            FaixaOficial(
                "3 acertos + 1 trevo", 3, "fixo",
                valor_fixo=24.0, extra="1 trevo",
            ),
            FaixaOficial(
                "3 acertos + 2 trevos", 3, "fixo",
                valor_fixo=50.0, extra="2 trevos",
            ),
            FaixaOficial(
                "4 acertos + 1 ou nenhum trevo", 4, "percentual_restante",
                percentual=0.06, extra="1 ou nenhum",
            ),
            FaixaOficial(
                "4 acertos + 2 trevos", 4, "percentual_restante",
                percentual=0.06, extra="2 trevos",
            ),
            FaixaOficial(
                "5 acertos + 1 ou nenhum trevo", 5, "percentual_restante",
                percentual=0.08, extra="1 ou nenhum",
            ),
            FaixaOficial(
                "5 acertos + 2 trevos", 5, "percentual_restante",
                percentual=0.08, extra="2 trevos",
            ),
            FaixaOficial(
                "6 acertos + 1 ou nenhum trevo", 6, "percentual_restante",
                percentual=0.10, extra="1 ou nenhum",
            ),
            FaixaOficial(
                "6 acertos + 2 trevos", 6, "percentual_restante",
                percentual=0.62, extra="2 trevos", principal=True,
            ),
        ]

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        return [
            "Prêmio bruto = 43,79% da arrecadação; 5% desse bruto vai à reserva garantidora.",
            "Fixos: 2+1 trevo R$ 6 · 2+2 R$ 12 · 3+1 R$ 24 · 3+2 R$ 50",
            "Do restante: 62% para 6+2 trevos (1ª faixa), 10% para 6+1 ou nenhum,",
            "8% para 5+2 e 5+1 ou nenhum, 6% para 4+2 e 4+1 ou nenhum.",
        ]
