"""Carrinho persistido pelo usuário, por modalidade."""

from __future__ import annotations

from dataclasses import dataclass, field

from caixa_apostas.domain.jogo import Jogo

ORIGENS = ("manual", "import")


@dataclass
class CarrinhoSalvo:
    nome: str
    modalidade: str
    jogos: list[Jogo]
    teimosinha: int = 0
    cotas: int = 1
    origem: str = "manual"
    criado_em: str = ""
    id: int | None = None
    concurso: int | None = None
    ultimo_sorteado: int | None = None
    concurso_enviado: int | None = None
    enviado_em: str = ""
    extras: dict = field(default_factory=dict)
