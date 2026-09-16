"""Mapeia JSON HTTP para commands e queries."""

from __future__ import annotations

from typing import Any

from caixa_apostas import composition
from caixa_apostas.application import commands, queries
from caixa_apostas.domain.conferencia import dezenas_do_sorteio
from caixa_apostas.domain.geracao import pode_gerar
from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.domain.modalidade import Modalidade, obter_modalidade

CORES = {
    "mega-sena": "#209869",
    "mega-da-virada": "#209869",
    "lotofacil": "#930089",
    "lotofacil-independencia": "#930089",
    "quina": "#260085",
    "quina-sao-joao": "#260085",
    "lotomania": "#F78100",
    "dupla-sena": "#A61324",
    "dia-de-sorte": "#CB852B",
    "timemania": "#3FA435",
    "mais-milionaria": "#2E3078",
    "super-sete": "#A88CD3",
    "loteca": "#FF1A13",
}


def modalidade_json(m: Modalidade) -> dict[str, Any]:
    return {
        "chave": m.chave,
        "nome": m.nome,
        "min_dezenas": m.min_dezenas,
        "max_dezenas": m.max_dezenas,
        "dezena_min": m.dezena_min,
        "dezena_max": m.dezena_max,
        "largura_digitos": m.largura_digitos,
        "extra": m.extra,
        "especial": m.especial,
        "descricao_faixa": m.descricao_faixa,
        "cor": CORES.get(m.chave, "#005CA9"),
        "pode_gerar": pode_gerar(m),
        "sorteados": dezenas_do_sorteio(m),
    }


def jogo_de_json(item: dict[str, Any], linha: int = 0) -> Jogo:
    dezenas = [int(n) for n in item.get("dezenas") or []]
    extras = dict(item.get("extras") or {})
    ident = str(item.get("identificador") or "").strip()
    if not ident:
        ident = "".join(f"{n:02d}" for n in dezenas)
    return Jogo(
        identificador=ident,
        dezenas=dezenas,
        linha=int(item.get("linha") or linha),
        extras=extras,
        numeros_brutos=str(item.get("numeros_brutos") or ident),
    )


def jogo_json(jogo: Jogo) -> dict[str, Any]:
    return {
        "identificador": jogo.identificador,
        "dezenas": list(jogo.dezenas),
        "linha": jogo.linha,
        "extras": dict(jogo.extras),
        "numeros_brutos": jogo.numeros_brutos,
    }


def _modalidade(dados: dict[str, Any]) -> Modalidade:
    return obter_modalidade(str(dados.get("modalidade") or "lotofacil"))


def _jogos(dados: dict[str, Any]) -> list[Jogo]:
    return [
        jogo_de_json(item, i)
        for i, item in enumerate(dados.get("jogos") or [], start=1)
    ]


def api_modalidades() -> dict[str, Any]:
    return {
        "ok": True,
        "dados": [modalidade_json(m) for m in queries.listar_modalidades_query()],
    }


def api_parse_csv(dados: dict[str, Any]) -> dict[str, Any]:
    existentes = [
        jogo_de_json(item, i)
        for i, item in enumerate(dados.get("existentes") or [], start=1)
    ]
    saida = queries.parsear_csv_query(
        composition.arquivos,
        _modalidade(dados),
        str(dados.get("csv") or ""),
        str(dados.get("nome") or "planilha.csv"),
        existentes=existentes,
    )
    return {
        **saida,
        "jogos": [jogo_json(j) for j in saida["jogos"]],
    }


def api_surpresinha(dados: dict[str, Any]) -> dict[str, Any]:
    modalidade = _modalidade(dados)
    existentes = [
        jogo_de_json(item, i)
        for i, item in enumerate(dados.get("existentes") or [], start=1)
    ]
    novos = queries.gerar_surpresinha_query(
        modalidade,
        int(dados.get("dezenas") or modalidade.min_dezenas),
        int(dados.get("quantidade") or 1),
        existentes,
    )
    return {"ok": True, "jogos": [jogo_json(j) for j in novos]}


def api_simular(dados: dict[str, Any]) -> dict[str, Any]:
    return queries.simular_query(
        _modalidade(dados),
        _jogos(dados),
        teimosinha=int(dados.get("teimosinha") or 0),
        cotas=int(dados.get("cotas") or 1),
    )


def api_csv(dados: dict[str, Any]) -> tuple[bytes, str]:
    modalidade = _modalidade(dados)
    jogos = _jogos(dados)
    destino = (
        composition.RAIZ / "planilhas"
        / f"apostas_{modalidade.chave}_{len(jogos)}jogos.csv"
    )
    return commands.exportar_csv_command(
        composition.arquivos, destino, modalidade, jogos)


def api_resultado(dados: dict[str, Any]) -> dict[str, Any]:
    bruto = dados.get("concurso")
    numero = None
    if bruto not in (None, "", 0, "0"):
        try:
            numero = int(bruto)
        except (TypeError, ValueError) as exc:
            raise ValueError("informe o número do concurso") from exc
    return queries.buscar_resultado_query(
        composition.resultados, _modalidade(dados), numero)


def api_estimar(dados: dict[str, Any]) -> dict[str, Any]:
    ultimo = None
    if dados.get("ultimo") not in (None, "", 0, "0"):
        ultimo = int(dados.get("ultimo"))
    return queries.estimar_query(
        composition.resultados,
        _modalidade(dados),
        _jogos(dados),
        quantidade=int(dados.get("quantidade") or 10),
        ultimo=ultimo,
        premio_atual=dados.get("premio_atual"),
        cotas=int(dados.get("cotas") or 1),
        cache=list(dados.get("cache") or []),
    )


def api_conferir(dados: dict[str, Any]) -> dict[str, Any]:
    concurso = None
    if dados.get("concurso") not in (None, "", 0, "0"):
        concurso = int(dados.get("concurso"))
    return queries.conferir_query(
        _modalidade(dados),
        _jogos(dados),
        [int(n) for n in dados.get("dezenas") or []],
        dezenas2=[int(n) for n in dados.get("dezenas2") or []],
        mes=int(dados["mes"]) if dados.get("mes") else None,
        time=int(dados["time"]) if dados.get("time") else None,
        time_nome=str(dados.get("time_nome") or "") or None,
        trevos=[int(n) for n in dados.get("trevos") or []],
        rateio=dados.get("rateio"),
        cotas=int(dados.get("cotas") or 1),
        premio_atual=dados.get("premio_atual"),
        concurso=concurso,
        medias=dados.get("medias"),
    )


def api_enviar(dados: dict[str, Any]) -> dict[str, Any]:
    job_id = commands.enviar_apostas_command(
        jobs=composition.jobs,
        arquivos=composition.arquivos,
        sessao=composition.sessao,
        preenchimento=composition.preenchimento,
        raiz=composition.RAIZ,
        modalidade=_modalidade(dados),
        jogos=_jogos(dados),
        teimosinha=int(dados.get("teimosinha") or 0),
        nome=str(dados.get("nome") or "").strip(),
        salvar_favorito=bool(dados.get("salvar_favorito", True)),
    )
    return {"ok": True, "job_id": job_id}


def api_job(job_id: str) -> dict[str, Any]:
    return commands.consultar_job_query(composition.jobs, job_id)
