"""Contagem de acertos e prêmios de um volante contra o sorteio."""

from __future__ import annotations

import math
import re
from typing import Any

from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.domain.premio.tipos import FaixaRateio
from caixa_apostas.domain.modalidade import Modalidade
from caixa_apostas.domain.simulacao import formatar_reais, regra_da

_RE_FAIXA = re.compile(
    r"^(\d+)\s*acertos(?:\s*\+\s*(.+))?$",
    re.IGNORECASE,
)


def dezenas_do_sorteio(modalidade: Modalidade) -> int:
    try:
        return regra_da(modalidade).sorteados
    except ValueError:
        if modalidade.extra == "colunas":
            return 7
        if modalidade.extra == "loteca":
            return 14
        return modalidade.min_dezenas


def rotulos_rateio(rateio: list[FaixaRateio], tem_segundo: bool) -> list[str]:
    n = len(rateio)
    meio = n // 2 if tem_segundo and n >= 6 else None
    saida = []
    for i, faixa in enumerate(rateio):
        rotulo = (faixa.descricao or "").strip()
        if meio is not None and i >= meio and "(2º" not in rotulo.lower() and "(2o" not in rotulo.lower():
            rotulo = f"{rotulo} (2º sorteio)"
        saida.append(rotulo)
    return saida


def premios_do_jogo(
    jogo: Jogo,
    modalidade: Modalidade,
    sorteadas: list[int],
    *,
    segundo: list[int] | None = None,
    mes: int | None = None,
    time: int | None = None,
    time_nome: str | None = None,
    trevos: list[int] | None = None,
    rateio: list[FaixaRateio] | None = None,
) -> list[dict[str, Any]]:
    segundo = list(segundo or [])
    trevos = list(trevos or [])
    rateio = list(rateio or [])
    if not rateio:
        acertos = acertos_jogo(jogo, modalidade, sorteadas)
        extra = extra_bateu(jogo, modalidade, mes, time, time_nome, trevos)
        saida = []
        if acertos is not None and atinge_minimo(acertos, modalidade):
            saida.append(premio_dict(f"{acertos} acertos", 1, 0.0))
        if segundo:
            acertos2 = acertos_jogo(jogo, modalidade, segundo)
            if acertos2 is not None:
                saida.append(premio_dict(
                    f"{acertos2} acertos (2º sorteio)", 1, 0.0))
        if extra:
            saida.append(premio_dict(extra, 1, 0.0))
        return [p for p in saida if p["quantidade"]]

    premios: list[dict[str, Any]] = []
    rotulos = rotulos_rateio(rateio, bool(segundo))
    for faixa, rotulo in zip(rateio, rotulos):
        sorteio = segundo if segundo and "(2º" in rotulo else sorteadas
        qtd = quantidade_faixa(
            jogo, modalidade, sorteio, faixa, mes, time, time_nome, trevos,
        )
        if qtd:
            premios.append(premio_dict(rotulo, qtd, faixa.valor))
    return premios


def quantidade_faixa(
    jogo: Jogo,
    modalidade: Modalidade,
    sorteadas: list[int],
    faixa: FaixaRateio,
    mes: int | None,
    time: int | None,
    time_nome: str | None,
    trevos: list[int],
) -> int:
    desc = faixa.descricao.strip()
    baixa = desc.lower()
    if "mês" in baixa or "mes da sorte" in baixa:
        return 1 if mes_jogo(jogo) and mes and mes_jogo(jogo) == mes else 0
    if "time" in baixa:
        return 1 if time_bateu(jogo, time, time_nome) else 0

    parsed = alvo_faixa(desc)
    if not parsed:
        return 0
    alvo, extra_trevo = parsed
    if modalidade.extra in {"colunas", "loteca"}:
        return 1 if acertos_colunas(jogo.dezenas, sorteadas) == alvo else 0

    t = len(set(jogo.dezenas) & set(sorteadas))
    if extra_trevo:
        hits_trevo = len(set(trevos_jogo(jogo)) & set(trevos))
        if not trevo_casa(hits_trevo, extra_trevo):
            return 0
        return qtd_desdobrada(t, len(jogo.dezenas), dezenas_do_sorteio(modalidade), alvo)

    if usa_desdobramento(modalidade):
        return qtd_desdobrada(t, len(jogo.dezenas), dezenas_do_sorteio(modalidade), alvo)
    return 1 if t == alvo else 0


def atinge_minimo(acertos: int, modalidade: Modalidade) -> bool:
    try:
        regra = regra_da(modalidade)
    except ValueError:
        return acertos > 0
    if acertos >= regra.faixa_minima:
        return True
    return bool(regra.zero_tambem_premio and acertos == 0)


def usa_desdobramento(modalidade: Modalidade) -> bool:
    try:
        return modalidade.min_dezenas == regra_da(modalidade).sorteados
    except ValueError:
        return False


def qtd_desdobrada(acertos: int, marcados: int, simples: int, faixa: int) -> int:
    resto = simples - faixa
    if faixa > acertos or resto < 0:
        return 0
    fora = marcados - acertos
    if resto > fora or faixa > marcados:
        return 0
    try:
        return math.comb(acertos, faixa) * math.comb(fora, resto)
    except ValueError:
        return 0


def acertos_jogo(jogo: Jogo, modalidade: Modalidade, sorteadas: list[int]) -> int:
    if modalidade.extra == "colunas":
        return acertos_colunas(jogo.dezenas, sorteadas)
    return len(set(jogo.dezenas) & set(sorteadas))


def acertos_colunas(marcados: list[int], sorteadas: list[int]) -> int:
    return sum(1 for a, b in zip(marcados, sorteadas) if a == b)


def premio_dict(descricao: str, quantidade: int, valor: float) -> dict[str, Any]:
    total = quantidade * valor
    return {
        "descricao": descricao,
        "quantidade": quantidade,
        "valor_unitario": valor,
        "valor_unitario_formatado": formatar_reais(valor),
        "total": total,
        "total_formatado": formatar_reais(total),
    }


def extra_bateu(
    jogo: Jogo,
    modalidade: Modalidade,
    mes: int | None,
    time: int | None,
    time_nome: str | None,
    trevos: list[int],
) -> str | None:
    if modalidade.extra == "mes" and mes_jogo(jogo) and mes and mes_jogo(jogo) == mes:
        return "Mês da Sorte"
    if modalidade.extra == "time" and time_bateu(jogo, time, time_nome):
        return "Time do Coração"
    if modalidade.extra == "trevos" and trevos:
        n = len(set(trevos_jogo(jogo)) & set(trevos))
        if n:
            return f"{n} trevo(s)"
    return None


def mes_jogo(jogo: Jogo) -> int | None:
    valor = jogo.extras.get("mes")
    try:
        return int(valor) if valor is not None else None
    except (TypeError, ValueError):
        return None


def trevos_jogo(jogo: Jogo) -> list[int]:
    bruto = jogo.extras.get("trevos") or []
    if isinstance(bruto, list):
        return [int(n) for n in bruto]
    return []


def time_jogo(jogo: Jogo) -> int | None:
    valor = jogo.extras.get("time")
    try:
        return int(valor) if valor is not None else None
    except (TypeError, ValueError):
        return None


def time_bateu(jogo: Jogo, time: int | None, time_nome: str | None) -> bool:
    codigo = time_jogo(jogo)
    if time is not None and codigo is not None:
        return codigo == time
    if time_nome and codigo is not None:
        return str(codigo) in re.sub(r"\s+", " ", time_nome)
    return False


def trevo_casa(hits: int, texto: str) -> bool:
    extra = texto.lower()
    if "2 trevo" in extra:
        return hits == 2
    if "1 ou nenhum" in extra:
        return hits <= 1
    if "1 trevo" in extra:
        return hits == 1
    if "nenhum" in extra:
        return hits == 0
    return False


def p_trevos(texto: str) -> float:
    extra = texto.lower()
    if "2 trevo" in extra:
        return 1.0 / 15.0
    if "1 ou nenhum" in extra:
        return 14.0 / 15.0
    if "1 trevo" in extra:
        return 8.0 / 15.0
    if "nenhum" in extra:
        return 6.0 / 15.0
    return 1.0


def alvo_faixa(descricao: str) -> tuple[int, str] | None:
    texto = (descricao or "").strip()
    parsed = _RE_FAIXA.match(texto)
    if parsed:
        return int(parsed.group(1)), (parsed.group(2) or "").strip()
    extra = _RE_FAIXA.search(texto)
    if extra:
        return int(extra.group(1)), (extra.group(2) or "").strip()
    solto = re.search(
        r"(\d+)\s*(?:acertos|colunas|n[uú]meros|pontos)",
        texto,
        re.IGNORECASE,
    )
    if solto:
        return int(solto.group(1)), ""
    return None
