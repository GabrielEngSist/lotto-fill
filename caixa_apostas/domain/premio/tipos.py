"""Tipos compartilhados pelas estratégias de cálculo."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.domain.modalidade import Modalidade
from caixa_apostas.domain.simulacao import formatar_reais


@dataclass
class FaixaRateio:
    faixa: int
    descricao: str
    ganhadores: int
    valor: float


@dataclass
class ContextoCalculo:
    """Entrada única do cálculo: concurso, jogo e dezenas sorteadas."""

    concurso: int | None
    jogo: Jogo
    sorteadas: list[int]
    modalidade: Modalidade | None = None
    premio_atual: float | None = None
    medias: list[dict[str, Any]] | None = None
    dezenas2: list[int] = field(default_factory=list)
    mes: int | None = None
    time: int | None = None
    time_nome: str | None = None
    trevos: list[int] = field(default_factory=list)
    rateio: list[FaixaRateio] | None = None
    cotas: int = 1


@dataclass
class ResultadoFaixa:
    descricao: str
    quantidade: int
    valor_unitario: float
    regra: str = ""
    tipo_regra: str = ""

    @property
    def total(self) -> float:
        return self.quantidade * self.valor_unitario

    def as_dict(self) -> dict[str, Any]:
        return {
            "descricao": self.descricao,
            "quantidade": self.quantidade,
            "quantidade_formatada": str(self.quantidade),
            "valor_unitario": self.valor_unitario,
            "valor_unitario_formatado": formatar_reais(self.valor_unitario),
            "premio_medio": self.valor_unitario,
            "premio_medio_formatado": formatar_reais(self.valor_unitario),
            "total": self.total,
            "total_formatado": formatar_reais(self.total),
            "projetado": self.total,
            "projetado_formatado": formatar_reais(self.total),
            "regra": self.regra,
            "tipo_regra": self.tipo_regra,
        }


@dataclass
class ResultadoCalculo:
    concurso: int | None
    acertos: int
    contemplado: bool
    faixas: list[ResultadoFaixa]
    projetado: float
    regras: dict[str, Any] = field(default_factory=dict)
    acertos2: int | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "concurso": self.concurso,
            "acertos": self.acertos,
            "acertos2": self.acertos2,
            "contemplado": self.contemplado,
            "projetado": self.projetado,
            "projetado_formatado": formatar_reais(self.projetado),
            "faixas": [f.as_dict() for f in self.faixas],
            "regras": self.regras,
        }
