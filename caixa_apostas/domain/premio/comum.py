"""Helpers compartilhados pelas estratégias."""

from __future__ import annotations

import math
import re
from typing import Any

from caixa_apostas.domain.simulacao import formatar_reais

_RE_ACERTOS = re.compile(
    r"(\d+)\s*(?:acertos|colunas|n[uú]meros|pontos)",
    re.IGNORECASE,
)


def ganhadores_inteiro(valor: object) -> int:
    """Média de ganhadores arredondada para baixo (inteiro anterior)."""
    try:
        numero = float(valor or 0)
    except (TypeError, ValueError):
        return 0
    if numero < 0:
        return 0
    return math.floor(numero + 1e-12)


def acertos_da_descricao(descricao: str) -> int | None:
    achado = _RE_ACERTOS.search(descricao or "")
    return int(achado.group(1)) if achado else None


def concurso_final_0(concurso: int | None) -> bool:
    return bool(concurso) and int(concurso) % 10 == 0


def indexar_por_acertos(medias: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    saida: dict[int, dict[str, Any]] = {}
    for media in medias:
        acertos = acertos_da_descricao(str(media.get("descricao") or ""))
        if acertos is not None:
            saida[acertos] = media
    return saida


def faixa_vazia(acertos: int) -> dict[str, Any]:
    return {
        "faixa": 0,
        "descricao": f"{acertos} acertos",
        "ganhadores_medio": 0.0,
        "ganhadores_inteiro": 0,
        "fatia_pct": 0.0,
    }


def preencher_faixa(
    base: dict[str, Any],
    *,
    premio_unitario: float,
    fatia: float,
    ganhadores: int,
    tipo: str,
    regra: str,
    percentual: float | None = None,
) -> dict[str, Any]:
    copia = dict(base)
    copia["ganhadores_inteiro"] = ganhadores
    copia["ganhadores_formatado"] = f"{ganhadores:,}".replace(",", ".")
    copia["fatia_media"] = fatia
    copia["fatia_pct"] = percentual if percentual is not None else copia.get(
        "fatia_pct", 0.0)
    copia["premio_medio"] = premio_unitario
    copia["premio_se_entrar"] = (
        premio_unitario if tipo == "fixo" else fatia / (ganhadores + 1.0)
    )
    copia["tipo_regra"] = tipo
    copia["regra"] = regra
    copia["fatia_formatada"] = formatar_reais(fatia)
    copia["premio_medio_formatado"] = formatar_reais(premio_unitario)
    copia["premio_se_entrar_formatado"] = formatar_reais(
        copia["premio_se_entrar"])
    copia["fatia_pct_formatada"] = (
        f"{percentual * 100:.0f}%".replace(".", ",")
        if percentual is not None
        else copia.get("fatia_pct_formatada", "—")
    )
    return copia


def passo_de_media(media: dict[str, Any], pago: float | None = None) -> dict[str, Any]:
    return {
        "descricao": media.get("descricao"),
        "tipo": media.get("tipo_regra") or "historico",
        "regra": media.get("regra") or "",
        "ganhadores": media.get("ganhadores_inteiro"),
        "ganhadores_formatado": media.get("ganhadores_formatado") or "—",
        "fatia": pago if pago is not None else media.get("fatia_media"),
        "fatia_formatada": media.get("fatia_formatada") or "—",
        "premio": media.get("premio_medio"),
        "premio_formatado": media.get("premio_medio_formatado") or "—",
    }


def resumo_regras(
    *,
    chave: str,
    nome: str,
    especializada: bool,
    premio: float | None,
    concurso: int | None,
    regras: list[str],
    passos: list[dict[str, Any]],
    observacao: str = "",
    **extra: Any,
) -> dict[str, Any]:
    saida = {
        "estrategia": chave or "generica",
        "nome": nome or "Genérica",
        "especializada": especializada,
        "premio_atual": premio,
        "premio_atual_formatado": formatar_reais(premio) if premio else None,
        "concurso": concurso,
        "final_0": concurso_final_0(concurso),
        "regras": regras,
        "passos": passos,
        "observacao": observacao,
    }
    saida.update(extra)
    return saida


def achar_media(medias: list[dict[str, Any]], descricao: str) -> dict[str, Any] | None:
    alvo = _norm_desc(descricao)
    for media in medias:
        if _norm_desc(str(media.get("descricao") or "")) == alvo:
            return media
    return None


def _norm_desc(texto: str) -> str:
    return re.sub(r"\s+", " ", (texto or "").strip().lower())
