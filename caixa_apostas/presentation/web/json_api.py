"""Mapeia JSON HTTP para commands e queries."""

from __future__ import annotations

from typing import Any

from caixa_apostas import composition
from caixa_apostas.application import commands, queries
from caixa_apostas.domain.carrinho import CarrinhoSalvo
from caixa_apostas.domain.conferencia import dezenas_do_sorteio
from caixa_apostas.domain.favorito import ApostaFavorita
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


def url_caixa(m: Modalidade) -> str:
    return f"https://www.loteriasonline.caixa.gov.br/silce-web/#/{m.hash_path}"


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


def api_completar_surpresinhas(dados: dict[str, Any]) -> dict[str, Any]:
    modalidade = _modalidade(dados)
    existentes = [
        jogo_de_json(item, i)
        for i, item in enumerate(dados.get("jogos") or [], start=1)
    ]
    saida = queries.completar_surpresinhas_query(
        modalidade,
        existentes,
        teto=float(dados.get("teto") or 0),
        modo=str(dados.get("modo") or "valor"),
        quantidade=dados.get("quantidade"),
        teimosinha=int(dados.get("teimosinha") or 0),
    )
    return {
        "ok": True,
        "jogos": [jogo_json(j) for j in saida["jogos"]],
        "quantidade": saida["quantidade"],
        "total_jogos": saida["total_jogos"],
        "total": saida["total_formatado"],
        "teto": saida["teto_formatado"],
        "limitado_pelo_teto": bool(saida["limitado_pelo_teto"]),
        "modo": saida["modo"],
    }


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
    modalidade = _modalidade(dados)
    cid = dados.get("id") or dados.get("carrinho_id")
    item = None
    if cid:
        try:
            item, info = commands.marcar_concurso_envio_command(
                composition.carrinhos,
                composition.resultados,
                int(cid),
                modalidade,
            )
        except (KeyError, TypeError, ValueError):
            item = None
            info = queries.identificar_concurso_aberto(
                composition.resultados, modalidade)
    else:
        info = queries.identificar_concurso_aberto(
            composition.resultados, modalidade)
    job_id = commands.enviar_apostas_command(
        jobs=composition.jobs,
        arquivos=composition.arquivos,
        sessao=composition.sessao,
        preenchimento=composition.preenchimento,
        raiz=composition.RAIZ,
        modalidade=modalidade,
        jogos=_jogos(dados),
        teimosinha=int(dados.get("teimosinha") or 0),
        nome=str(dados.get("nome") or "").strip(),
        salvar_favorito=bool(dados.get("salvar_favorito", True)),
    )
    saida = {
        "ok": True,
        "job_id": job_id,
        "url": url_caixa(modalidade),
        "concurso": info.get("concurso"),
        "ultimo_sorteado": info.get("ultimo_sorteado"),
    }
    if item is not None:
        saida["carrinho"] = carrinho_json(item)
    return saida


def api_job(job_id: str) -> dict[str, Any]:
    return commands.consultar_job_query(composition.jobs, job_id)


def carrinho_json(item: CarrinhoSalvo) -> dict[str, Any]:
    try:
        nome_mod = obter_modalidade(item.modalidade).nome
    except Exception:
        nome_mod = item.modalidade
    return {
        "id": item.id,
        "nome": item.nome,
        "modalidade": item.modalidade,
        "modalidade_nome": nome_mod,
        "teimosinha": item.teimosinha,
        "cotas": item.cotas,
        "origem": item.origem,
        "criado_em": item.criado_em,
        "concurso": item.concurso,
        "ultimo_sorteado": item.ultimo_sorteado,
        "concurso_enviado": item.concurso_enviado,
        "enviado_em": item.enviado_em or None,
        "jogos": [jogo_json(j) for j in item.jogos],
    }


def api_listar_carrinhos(modalidade: str | None = None) -> list[dict[str, Any]]:
    return [
        carrinho_json(item)
        for item in queries.listar_carrinhos_query(
            composition.carrinhos, modalidade)
    ]


def api_salvar_carrinho(dados: dict[str, Any]) -> dict[str, Any]:
    cid = dados.get("id") or dados.get("carrinho_id")
    try:
        cid = int(cid) if cid not in (None, "", 0, "0") else None
    except (TypeError, ValueError):
        cid = None
    item = commands.salvar_carrinho_command(
        composition.carrinhos,
        nome=str(dados.get("nome") or "").strip(),
        modalidade=_modalidade(dados),
        jogos=_jogos(dados),
        teimosinha=int(dados.get("teimosinha") or 0),
        cotas=int(dados.get("cotas") or 1),
        origem=str(dados.get("origem") or "manual"),
        carrinho_id=cid,
        resultados=composition.resultados,
    )
    return {"ok": True, **carrinho_json(item)}


def api_obter_carrinho(carrinho_id: int) -> dict[str, Any]:
    return {
        "ok": True,
        **carrinho_json(
            queries.obter_carrinho_query(composition.carrinhos, carrinho_id)
        ),
    }


def api_concurso_atual(modalidade: str) -> dict[str, Any]:
    return queries.identificar_concurso_aberto(
        composition.resultados,
        obter_modalidade(modalidade or "lotofacil"),
    )


def api_excluir_carrinho(carrinho_id: int) -> dict[str, Any]:
    commands.excluir_carrinho_command(composition.carrinhos, carrinho_id)
    return {"ok": True}


def favorito_json(item: ApostaFavorita) -> dict[str, Any]:
    try:
        nome_mod = obter_modalidade(item.modalidade).nome
    except Exception:
        nome_mod = item.modalidade
    return {
        "id": item.id,
        "nome": item.nome,
        "modalidade": item.modalidade,
        "modalidade_nome": nome_mod,
        "chave": item.chave,
        "criado_em": item.criado_em,
        "jogo": jogo_json(item.jogo),
    }


def api_listar_favoritos(modalidade: str | None = None) -> list[dict[str, Any]]:
    return [
        favorito_json(item)
        for item in queries.listar_favoritos_query(
            composition.favoritos, modalidade)
    ]


def api_salvar_favorito(dados: dict[str, Any]) -> dict[str, Any]:
    item = commands.salvar_favorito_command(
        composition.favoritos,
        modalidade=_modalidade(dados),
        jogo=jogo_de_json(dados, int(dados.get("linha") or 0)),
        nome=str(dados.get("nome") or "").strip(),
    )
    return {"ok": True, **favorito_json(item)}


def api_excluir_favorito(favorito_id: int) -> dict[str, Any]:
    commands.excluir_favorito_command(composition.favoritos, favorito_id)
    return {"ok": True}


def api_estatisticas(modalidade: str) -> dict[str, Any]:
    return queries.estatisticas_query(
        composition.resultados,
        composition.carrinhos,
        obter_modalidade(modalidade or "lotofacil"),
    )


def api_atualizar_resultados(dados: dict[str, Any]) -> dict[str, Any]:
    bruto = dados.get("quantidade")
    if bruto in (None, ""):
        quantidade = 200
    else:
        quantidade = int(bruto)
    return commands.atualizar_resultados_command(
        composition.resultados,
        _modalidade(dados),
        quantidade=quantidade,
    )
