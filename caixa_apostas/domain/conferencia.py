"""Confere jogos com o sorteio e estima a premiação — regras de domínio."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.domain.premio import aplicar_regras_premio, estrategia_da, ganhadores_inteiro
from caixa_apostas.domain.premio.acertos import (
    acertos_jogo as _acertos_jogo,
    alvo_faixa as _alvo_faixa,
    atinge_minimo as _atinge_minimo,
    dezenas_do_sorteio,
    mes_jogo as _mes_jogo,
    p_trevos as _p_trevos,
    premios_do_jogo as _premios_do_jogo,
    qtd_desdobrada as _qtd_desdobrada,
    rotulos_rateio as _rotulos_rateio,
    time_jogo as _time_jogo,
    usa_desdobramento as _usa_desdobramento,
)
from caixa_apostas.domain.premio.tipos import FaixaRateio
from caixa_apostas.domain.modalidade import Modalidade
from caixa_apostas.domain.simulacao import (
    formatar_reais,
    hipergeometrica,
    universo,
    valor_por_cota,
)


@dataclass
class ResultadoOficial:
    encontrado: bool
    numero: int | None = None
    data: str | None = None
    dezenas: list[int] = field(default_factory=list)
    dezenas2: list[int] = field(default_factory=list)
    mes: int | None = None
    time_nome: str | None = None
    trevos: list[int] = field(default_factory=list)
    rateio: list[FaixaRateio] = field(default_factory=list)
    aviso: str | None = None
    proximo: int | None = None
    data_proximo: str | None = None


def media_das_faixas(resultados: list[ResultadoOficial]) -> list[dict[str, Any]]:
    """Média de ganhadores por faixa (o valor do prêmio vem das regras da modalidade)."""
    por_desc: dict[str, list[FaixaRateio]] = {}
    n_concursos = 0
    pago_geral = 0.0
    for res in resultados:
        if not res.rateio:
            continue
        n_concursos += 1
        rotulos = _rotulos_rateio(res.rateio, bool(res.dezenas2))
        for rotulo, faixa in zip(rotulos, res.rateio):
            pago_geral += faixa.valor * faixa.ganhadores
            por_desc.setdefault(rotulo, []).append(faixa)
    n_concursos = max(1, n_concursos)
    saida = []
    for descricao, itens in por_desc.items():
        soma_pago = sum(f.valor * f.ganhadores for f in itens)
        soma_ganhadores = sum(f.ganhadores for f in itens)
        premio_medio = (
            soma_pago / soma_ganhadores) if soma_ganhadores else 0.0
        ganhadores = soma_ganhadores / n_concursos
        ganhadores_piso = ganhadores_inteiro(ganhadores)
        fatia = soma_pago / n_concursos
        fatia_pct = (soma_pago / pago_geral) if pago_geral else 0.0
        saida.append({
            "faixa": itens[0].faixa,
            "descricao": descricao,
            "amostras": n_concursos,
            "ganhadores_total": soma_ganhadores,
            "premio_total": soma_pago,
            "ganhadores_medio": ganhadores,
            "ganhadores_inteiro": ganhadores_piso,
            "fatia_media": fatia,
            "fatia_pct": fatia_pct,
            "premio_medio": premio_medio,
            "premio_se_entrar": fatia / (ganhadores + 1.0),
            "ganhadores_formatado": f"{ganhadores_piso:,}".replace(",", "."),
            "fatia_formatada": formatar_reais(fatia),
            "fatia_pct_formatada": f"{fatia_pct * 100:.1f}%".replace(".", ","),
            "premio_medio_formatado": formatar_reais(premio_medio),
            "premio_se_entrar_formatado": formatar_reais(
                fatia / (ganhadores + 1.0)),
        })
    return saida


def parse_reais(valor: object) -> float | None:
    if valor in (None, ""):
        return None
    if isinstance(valor, (int, float)):
        numero = float(valor)
        return numero if numero > 0 else None
    texto = str(valor).strip().upper().replace("R$", "").replace(" ", "")
    if not texto:
        return None
    if "," in texto and "." in texto:
        texto = texto.replace(".", "").replace(",", ".")
    elif "," in texto:
        texto = texto.replace(",", ".")
    try:
        numero = float(texto)
    except ValueError as exc:
        raise ValueError(
            "prêmio atual inválido. Use 1500000 ou 1.500.000,00") from exc
    return numero if numero > 0 else None


def aplicar_premio_atual(
    medias: list[dict[str, Any]],
    premio: float,
    modalidade: Modalidade | str | None = None,
    concurso: int | None = None,
) -> list[dict[str, Any]]:
    """Aplica o prêmio atual pelas regras da modalidade (ganhadores = média piso)."""
    saida, _resumo = aplicar_regras_premio(
        medias, premio, modalidade, concurso)
    return saida


def aplicar_cotas(
    medias: list[dict[str, Any]],
    cotas: int,
) -> list[dict[str, Any]]:
    """Divide o prêmio de cada faixa pela quantidade de cotas do bolão."""
    n = max(1, int(cotas or 1))
    if n == 1:
        return medias
    saida = []
    for media in medias:
        copia = dict(media)
        if copia.get("premio_medio") is None:
            saida.append(copia)
            continue
        copia["premio_medio"] = float(media["premio_medio"]) / n
        copia["premio_se_entrar"] = float(media["premio_se_entrar"]) / n
        copia["premio_medio_formatado"] = formatar_reais(copia["premio_medio"])
        copia["premio_se_entrar_formatado"] = formatar_reais(
            copia["premio_se_entrar"])
        saida.append(copia)
    return saida


def estimar_volante(
    jogo: Jogo,
    modalidade: Modalidade,
    medias: list[dict[str, Any]],
    resultados: list[ResultadoOficial] | None = None,
    cotas: int = 1,
) -> dict[str, Any]:
    if len(jogo.dezenas) < modalidade.min_dezenas and modalidade.extra not in {"colunas", "loteca"}:
        raise ValueError(
            f"marque pelo menos {modalidade.min_dezenas} dezenas no volante"
        )
    teorico = _estimativa_teorica(jogo, modalidade, medias)
    realizado = None
    contemplado_ultimo = False
    if resultados:
        totais = []
        for res in resultados:
            conf = conferir_jogos(
                [jogo],
                modalidade,
                res.dezenas,
                dezenas2=res.dezenas2,
                mes=res.mes,
                time_nome=res.time_nome,
                trevos=res.trevos,
                rateio=res.rateio,
            )
            totais.append(conf["total"])
        pessoas = max(1, int(cotas or 1))
        media_val = _media(totais) / pessoas
        melhor_val = (max(totais) if totais else 0.0) / pessoas
        ultimo = resultados[0]
        calc = estrategia_da(modalidade).calcular(
            ultimo.numero,
            jogo,
            ultimo.dezenas,
            modalidade=modalidade,
            medias=medias,
            dezenas2=ultimo.dezenas2,
            mes=ultimo.mes,
            time_nome=ultimo.time_nome,
            trevos=ultimo.trevos,
            rateio=ultimo.rateio,
            cotas=cotas,
        )
        contemplado_ultimo = calc.contemplado
        linhas_hit = [_linha_calculo(faixa.as_dict()) for faixa in calc.faixas]
        projetado = calc.projetado
        realizado = {
            "media": media_val,
            "media_formatada": formatar_reais(media_val),
            "melhor": melhor_val,
            "melhor_formatado": formatar_reais(melhor_val),
            "concursos": len(totais),
            "linhas": linhas_hit,
            "projetado": projetado,
            "projetado_formatado": formatar_reais(projetado),
            "estrategia": calc.regras,
        }
    return {
        "ok": True,
        "dezenas": list(jogo.dezenas),
        "extras": dict(jogo.extras or {}),
        "texto": jogo.dezenas_formatadas(modalidade.largura_digitos),
        "teorico": teorico,
        "realizado": realizado,
        "contemplado_ultimo": contemplado_ultimo,
        "projetado": (realizado or {}).get("projetado", teorico["total"]),
        "projetado_formatado": (realizado or {}).get("projetado_formatado", teorico["total_formatado"]),
    }


def _linha_calculo(faixa: dict[str, Any]) -> dict[str, Any]:
    quantidade = faixa.get("quantidade") or 0
    total = faixa.get("total") or 0.0
    return {
        **faixa,
        "quantidade_media": quantidade,
        "quantidade_media_formatada": faixa.get("quantidade_formatada") or str(quantidade),
        "total_medio": total,
        "total_medio_formatado": faixa.get("total_formatado") or formatar_reais(total),
    }


def _estimativa_teorica(
    jogo: Jogo,
    modalidade: Modalidade,
    medias: list[dict[str, Any]],
) -> dict[str, Any]:
    linhas = []
    ev_medio = 0.0
    ev_entrar = 0.0
    for media in medias:
        esperados = _premios_esperados(jogo, modalidade, media)
        ev_medio += esperados * float(media["premio_medio"])
        ev_entrar += esperados * float(media["premio_se_entrar"])
        linhas.append({
            "descricao": media["descricao"],
            "premios_esperados": esperados,
            "ganhadores_medio": media["ganhadores_medio"],
            "fatia_pct": media["fatia_pct"],
            "valor_medio": media["premio_medio"],
            "valor_se_entrar": media["premio_se_entrar"],
            "esperado_medio": esperados * float(media["premio_medio"]),
            "esperado_se_entrar": esperados * float(media["premio_se_entrar"]),
            "premios_formatado": f"{esperados:.4f}".replace(".", ","),
            "esperado_formatado": formatar_reais(esperados * float(media["premio_medio"])),
        })
    contempladas = [
        linha for linha in linhas
        if linha["premios_esperados"] > 0 and round(linha["esperado_medio"] * 100) > 0
    ]
    return {
        "linhas": contempladas,
        "total": ev_medio,
        "total_formatado": formatar_reais(ev_medio),
        "total_se_entrar": ev_entrar,
        "total_se_entrar_formatado": formatar_reais(ev_entrar),
    }


def _premios_esperados(jogo: Jogo, modalidade: Modalidade, media: dict[str, Any]) -> float:
    desc = str(media["descricao"])
    baixa = desc.lower()
    if "mês" in baixa or "mes da sorte" in baixa:
        return 1.0 / 12.0 if _mes_jogo(jogo) else 0.0
    if "time" in baixa:
        return 1.0 / 80.0 if _time_jogo(jogo) is not None else 0.0
    parsed = _alvo_faixa(desc)
    if not parsed:
        return 0.0
    alvo, extra_trevo = parsed
    k = len(jogo.dezenas)
    s = dezenas_do_sorteio(modalidade)
    n = universo(modalidade)
    if modalidade.extra == "colunas":
        # cada coluna 0-9, P(acerto)=1/10; faixa = exatamente `alvo` colunas
        return _binomial(7, 0.1, alvo) if k >= 7 else 0.0
    if modalidade.extra == "loteca":
        return 0.0
    if _usa_desdobramento(modalidade):
        esperados = 0.0
        for t in range(0, min(k, s) + 1):
            esperados += hipergeometrica(n, s, k, t) * \
                _qtd_desdobrada(t, k, s, alvo)
    else:
        esperados = hipergeometrica(n, s, k, alvo)
    if extra_trevo:
        esperados *= _p_trevos(extra_trevo)
    return esperados


def _binomial(ensaios: int, p: float, k: int) -> float:
    if k < 0 or k > ensaios:
        return 0.0
    return math.comb(ensaios, k) * (p ** k) * ((1.0 - p) ** (ensaios - k))


def _media(valores: list[float]) -> float:
    if not valores:
        return 0.0
    return sum(valores) / len(valores)


def resultado_json(res: ResultadoOficial) -> dict[str, Any]:
    return {
        "ok": True,
        "encontrado": res.encontrado,
        "numero": res.numero,
        "data": res.data,
        "dezenas": res.dezenas,
        "dezenas2": res.dezenas2,
        "mes": res.mes,
        "time_nome": res.time_nome,
        "trevos": res.trevos,
        "rateio": [faixa_json(f) for f in res.rateio],
        "aviso": res.aviso,
        "proximo": res.proximo,
        "data_proximo": res.data_proximo,
    }


def resultado_de_json(dados: dict[str, Any] | None) -> ResultadoOficial:
    if not isinstance(dados, dict):
        return ResultadoOficial(False)
    numero = dados.get("numero")
    try:
        numero_int = int(numero) if numero not in (None, "", 0, "0") else None
    except (TypeError, ValueError):
        numero_int = None
    proximo = dados.get("proximo")
    try:
        proximo_int = int(proximo) if proximo not in (
            None, "", 0, "0") else None
    except (TypeError, ValueError):
        proximo_int = None
    return ResultadoOficial(
        encontrado=bool(dados.get("encontrado")),
        numero=numero_int,
        data=str(dados["data"]) if dados.get("data") else None,
        dezenas=[int(n) for n in dados.get("dezenas") or []],
        dezenas2=[int(n) for n in dados.get("dezenas2") or []],
        mes=int(dados["mes"]) if dados.get("mes") else None,
        time_nome=str(dados["time_nome"]) if dados.get("time_nome") else None,
        trevos=[int(n) for n in dados.get("trevos") or []],
        rateio=rateio_de_json(dados.get("rateio")),
        aviso=str(dados["aviso"]) if dados.get("aviso") else None,
        proximo=proximo_int,
        data_proximo=str(dados["data_proximo"]) if dados.get(
            "data_proximo") else None,
    )


def faixa_json(faixa: FaixaRateio) -> dict[str, Any]:
    return {
        "faixa": faixa.faixa,
        "descricao": faixa.descricao,
        "ganhadores": faixa.ganhadores,
        "valor": faixa.valor,
        "valor_formatado": formatar_reais(faixa.valor),
    }


def conferir_jogos(
    jogos: list[Jogo],
    modalidade: Modalidade,
    dezenas: list[int],
    *,
    dezenas2: list[int] | None = None,
    mes: int | None = None,
    time: int | None = None,
    time_nome: str | None = None,
    trevos: list[int] | None = None,
    rateio: list[FaixaRateio] | None = None,
    cotas: int = 1,
) -> dict[str, Any]:
    if not jogos:
        raise ValueError("o carrinho está vazio")
    sorteadas = [int(n) for n in dezenas]
    if not sorteadas:
        raise ValueError("marque as dezenas sorteadas no volante do resultado")
    esperado = dezenas_do_sorteio(modalidade)
    if modalidade.extra not in {"colunas", "loteca"} and len(sorteadas) != esperado:
        raise ValueError(
            f"{modalidade.nome} sorteia {esperado} dezenas; vieram {len(sorteadas)}"
        )
    segundo = [int(n) for n in (dezenas2 or [])]
    trevos_ok = [int(n) for n in (trevos or [])]
    faixas = list(rateio or [])
    linhas = []
    totais_faixa: dict[str, dict[str, Any]] = {}
    total = 0.0
    ganhadores = 0
    for i, jogo in enumerate(jogos, start=1):
        premios = _premios_do_jogo(
            jogo,
            modalidade,
            sorteadas,
            segundo=segundo,
            mes=mes,
            time=time,
            time_nome=time_nome,
            trevos=trevos_ok,
            rateio=faixas,
        )
        valor = sum(p["total"] for p in premios)
        acertos = _acertos_jogo(jogo, modalidade, sorteadas)
        if any(p["quantidade"] for p in premios) and (faixas or valor > 0 or _atinge_minimo(acertos, modalidade)):
            ganhadores += 1
        total += valor
        item = {
            "indice": i,
            "dezenas": list(jogo.dezenas),
            "extras": dict(jogo.extras or {}),
            "acertos": acertos,
            "premios": premios,
            "total": valor,
            "total_formatado": formatar_reais(valor),
            "texto": jogo.dezenas_formatadas(modalidade.largura_digitos),
            "contemplado": any(p["quantidade"] for p in premios),
        }
        if segundo:
            item["acertos2"] = _acertos_jogo(jogo, modalidade, segundo)
        linhas.append(item)
        for premio in premios:
            chave = premio["descricao"]
            bucket = totais_faixa.setdefault(
                chave,
                {"descricao": chave, "quantidade": 0,
                    "valor_unitario": premio["valor_unitario"], "total": 0.0},
            )
            bucket["quantidade"] += premio["quantidade"]
            bucket["total"] += premio["total"]
    resumo = []
    rotulos = _rotulos_rateio(faixas, bool(segundo))
    for faixa, chave in zip(faixas, rotulos):
        bucket = totais_faixa.get(chave) or {
            "descricao": chave,
            "quantidade": 0,
            "valor_unitario": faixa.valor,
            "total": 0.0,
        }
        resumo.append({
            **bucket,
            "valor_unitario_formatado": formatar_reais(bucket["valor_unitario"]),
            "total_formatado": formatar_reais(bucket["total"]),
            "acumulou": faixa.valor <= 0 and faixa.ganhadores == 0,
        })
    if not faixas:
        resumo = [
            {
                **bucket,
                "valor_unitario_formatado": formatar_reais(bucket["valor_unitario"]),
                "total_formatado": formatar_reais(bucket["total"]),
                "acumulou": False,
            }
            for bucket in totais_faixa.values()
        ]
    return {
        "ok": True,
        "dezenas": sorteadas,
        "dezenas2": segundo,
        "jogos": linhas,
        "resumo_faixas": resumo,
        "premiados": ganhadores,
        "quantidade": len(jogos),
        "total": total,
        "total_formatado": formatar_reais(total),
        "cotas": max(1, int(cotas or 1)),
        "por_cota": formatar_reais(valor_por_cota(total, cotas)),
        "tem_rateio": bool(faixas),
    }


def rateio_de_json(itens: list[dict[str, Any]] | None) -> list[FaixaRateio]:
    saida: list[FaixaRateio] = []
    for item in itens or []:
        saida.append(
            FaixaRateio(
                faixa=int(item.get("faixa") or 0),
                descricao=str(item.get("descricao") or item.get(
                    "descricaoFaixa") or "").strip(),
                ganhadores=int(item.get("ganhadores")
                               or item.get("numeroDeGanhadores") or 0),
                valor=float(item.get("valor") if item.get("valor")
                            is not None else item.get("valorPremio") or 0),
            )
        )
    return saida
