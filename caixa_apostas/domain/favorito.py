"""Nome padrão e apostas favoritas gravadas localmente."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from caixa_apostas.domain.jogo import Jogo


def nome_favorito_padrao(caminho_csv: str | Path, informado: str | None = None) -> str:
    if informado and informado.strip():
        return informado.strip()
    stem = Path(caminho_csv).stem.strip()
    return stem or "carrinho"


def chave_aposta(jogo: Jogo) -> str:
    dez = "-".join(str(int(n)) for n in sorted(jogo.dezenas))
    extras = dict(jogo.extras or {})
    trevos = extras.get("trevos") or []
    trevos_txt = ".".join(str(int(n)) for n in sorted(trevos))
    bits = []
    if extras.get("mes") not in (None, ""):
        bits.append(f"m{extras['mes']}")
    if extras.get("time") not in (None, ""):
        bits.append(f"t{extras['time']}")
    if trevos_txt:
        bits.append(f"v{trevos_txt}")
    return f"{dez}#{'|'.join(bits)}" if bits else dez


@dataclass
class ApostaFavorita:
    modalidade: str
    jogo: Jogo
    chave: str = ""
    nome: str = ""
    criado_em: str = ""
    id: int | None = None
