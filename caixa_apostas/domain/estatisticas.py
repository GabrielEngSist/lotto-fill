"""Estatísticas locais: frequência de dezenas, média do jogador e jogos quentes."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any

from caixa_apostas.domain.jogo import Jogo, chave_aposta
from caixa_apostas.domain.modalidade import Modalidade, listar_modalidades
from caixa_apostas.domain.premio.acertos import acertos_jogo
from caixa_apostas.domain.conferencia import ResultadoOficial

_PONTOS_CURVA = 80


def chaves_da_familia(modalidade: Modalidade) -> set[str]:
    return {m.chave for m in listar_modalidades() if m.api_slug == modalidade.api_slug}


def frequencia_dezenas(
    resultados: list[ResultadoOficial],
    modalidade: Modalidade,
) -> tuple[dict[int, int], list[int]]:
    contagem = {n: 0 for n in range(
        modalidade.dezena_min, modalidade.dezena_max + 1)}
    amostras: list[int] = []
    for res in resultados:
        for n in list(res.dezenas or []) + list(res.dezenas2 or []):
            if n in contagem:
                contagem[n] += 1
                amostras.append(n)
    return contagem, amostras


def normal_da_amostra(
    amostras: list[int],
    x_min: float,
    x_max: float,
) -> dict[str, Any] | None:
    n = len(amostras)
    if n < 2:
        return None
    mu = sum(amostras) / n
    var = sum((x - mu) ** 2 for x in amostras) / (n - 1)
    sigma = math.sqrt(var) if var > 0 else 0.0
    curva = []
    if sigma > 0:
        passo = (x_max - x_min) / _PONTOS_CURVA
        for i in range(_PONTOS_CURVA + 1):
            x = x_min + passo * i
            dens = math.exp(-0.5 * ((x - mu) / sigma) ** 2)
            dens /= sigma * math.sqrt(2.0 * math.pi)
            curva.append({"x": round(x, 4), "y": round(dens, 8)})
    return {
        "media": round(mu, 4),
        "desvio": round(sigma, 4),
        "amostras": n,
        "curva": curva,
    }


def historico_jogador(
    jogos: list[Jogo],
    resultados: list[ResultadoOficial],
    modalidade: Modalidade,
) -> dict[str, Any]:
    freq: Counter[int] = Counter()
    soma = 0
    confrontos = 0
    vistos: set[tuple] = set()
    unicos: list[Jogo] = []
    for jogo in jogos:
        chave = chave_aposta(jogo, modalidade)
        if chave in vistos:
            continue
        vistos.add(chave)
        unicos.append(jogo)

    for jogo in unicos:
        for res in resultados:
            if not res.dezenas:
                continue
            acertos = acertos_jogo(jogo, modalidade, res.dezenas)
            freq[acertos] += 1
            soma += acertos
            confrontos += 1
            if res.dezenas2:
                acertos2 = acertos_jogo(jogo, modalidade, res.dezenas2)
                freq[acertos2] += 1
                soma += acertos2
                confrontos += 1

    max_acertos = 0
    if unicos:
        max_acertos = max(len(j.dezenas) for j in unicos)
    if resultados:
        max_acertos = max(
            max_acertos,
            max((len(r.dezenas or []) for r in resultados), default=0),
        )
    faixas = []
    for n in range(0, max_acertos + 1):
        qtd = int(freq.get(n, 0))
        faixas.append({
            "acertos": n,
            "quantidade": qtd,
            "pct": round(100.0 * qtd / confrontos, 2) if confrontos else 0.0,
        })
    return {
        "jogos": len(unicos),
        "concursos": len(resultados),
        "confrontos": confrontos,
        "media": round(soma / confrontos, 3) if confrontos else 0.0,
        "faixas": faixas,
    }


def jogos_mais_provaveis(
    contagem: dict[int, int],
    modalidade: Modalidade,
    quantidade: int = 5,
) -> list[Jogo]:
    ranked = sorted(contagem, key=lambda n: (-contagem[n], n))
    k = modalidade.min_dezenas
    if len(ranked) < k:
        return []
    saida: list[Jogo] = []
    vistos: set[tuple[int, ...]] = set()
    limite = min(quantidade, max(1, len(ranked) - k + 1))
    for i in range(limite):
        dezenas = sorted(ranked[i:i + k])
        chave = tuple(dezenas)
        if chave in vistos:
            continue
        vistos.add(chave)
        ident = "".join(f"{n:02d}" for n in dezenas)
        saida.append(Jogo(
            identificador=ident,
            dezenas=dezenas,
            linha=len(saida) + 1,
            numeros_brutos=ident,
        ))
    return saida


def montar_estatisticas(
    modalidade: Modalidade,
    resultados: list[ResultadoOficial],
    jogos: list[Jogo],
) -> dict[str, Any]:
    contagem, amostras = frequencia_dezenas(resultados, modalidade)
    normal = normal_da_amostra(
        amostras, float(modalidade.dezena_min), float(modalidade.dezena_max),
    )
    total_marcas = sum(contagem.values()) or 1
    dezenas = [
        {
            "numero": n,
            "vezes": contagem[n],
            "pct": round(100.0 * contagem[n] / total_marcas, 2),
            "densidade": round(contagem[n] / total_marcas, 6),
        }
        for n in range(modalidade.dezena_min, modalidade.dezena_max + 1)
    ]
    dezenas_ord = sorted(dezenas, key=lambda d: (-d["vezes"], d["numero"]))
    jogador = historico_jogador(jogos, resultados, modalidade)
    sugeridos = jogos_mais_provaveis(contagem, modalidade)
    return {
        "ok": True,
        "modalidade": modalidade.chave,
        "modalidade_nome": modalidade.nome,
        "concursos": len(resultados),
        "primeiro": resultados[-1].numero if resultados else None,
        "ultimo": resultados[0].numero if resultados else None,
        "jogador": jogador,
        "dezenas": dezenas,
        "mais_sairam": dezenas_ord[:10],
        "normal": normal,
        "sugeridos": [
            {
                "identificador": j.identificador,
                "dezenas": list(j.dezenas),
                "soma_frequencia": sum(contagem[n] for n in j.dezenas),
            }
            for j in sugeridos
        ],
    }
