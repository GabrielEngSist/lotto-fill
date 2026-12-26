"""Queries: leitura do estado (modalidades, conferência, estimativa, simulação)."""

from __future__ import annotations

from typing import Any

from caixa_apostas.application.ports import (
    ArquivoJogosPort,
    CarrinhosPort,
    FavoritosPort,
    ResultadoLoteriaPort,
)
from caixa_apostas.domain.carrinho import CarrinhoSalvo
from caixa_apostas.domain.estatisticas import chaves_da_familia, montar_estatisticas
from caixa_apostas.domain.conferencia import (
    conferir_jogos,
    estimar_volante,
    parse_reais,
    rateio_de_json,
    resultado_json,
)
from caixa_apostas.domain.favorito import ApostaFavorita
from caixa_apostas.domain.geracao import (
    Configuracao,
    chave_jogo,
    completar_com_surpresinhas,
    gerar_jogos,
)
from caixa_apostas.domain.jogo import Jogo, validar_jogos
from caixa_apostas.domain.modalidade import (
    Modalidade,
    concurso_atual_da_serie,
    listar_modalidades,
    modalidade_para_concurso,
)
from caixa_apostas.domain.premio import aplicar_regras_premio, ganhadores_inteiro
from caixa_apostas.domain.simulacao import (
    chance_conjunto,
    custo_com_teimosinha,
    formatar_chance,
    formatar_reais,
    linha_simulacao,
    simular_jogos,
    valor_por_cota,
)


def listar_modalidades_query() -> list[Modalidade]:
    return list(listar_modalidades())


def listar_carrinhos_query(
    carrinhos: CarrinhosPort,
    modalidade: str | None = None,
) -> list[CarrinhoSalvo]:
    chave = str(modalidade).strip() if modalidade else None
    return carrinhos.listar(chave or None)


def identificar_concurso_aberto(
    resultados: ResultadoLoteriaPort,
    modalidade: Modalidade,
    timeout: float = 8.0,
) -> dict[str, Any]:
    """Último resultado publicado na Caixa + 1 = concurso em aberto."""
    ultimo = None
    proximo = None
    try:
        res = resultados.buscar(modalidade, None, timeout)
    except Exception:
        res = None
    if res is not None and res.encontrado and res.numero:
        ultimo = int(res.numero)
        if res.proximo not in (None, "", 0, "0"):
            try:
                proximo = int(res.proximo)
            except (TypeError, ValueError):
                proximo = None
    if ultimo is None:
        try:
            locais = resultados.listar_locais(modalidade)
        except Exception:
            locais = []
        nums = [int(r.numero) for r in locais if getattr(r, "numero", None)]
        if nums:
            ultimo = max(nums)
    if ultimo is None:
        return {"ok": False, "ultimo_sorteado": None, "concurso": None}
    return {
        "ok": True,
        "ultimo_sorteado": ultimo,
        "concurso": concurso_atual_da_serie(ultimo, proximo),
    }


def estatisticas_query(
    resultados: ResultadoLoteriaPort,
    carrinhos: CarrinhosPort,
    modalidade: Modalidade,
) -> dict[str, Any]:
    oficiais = resultados.listar_locais(modalidade)
    familia = chaves_da_familia(modalidade)
    jogos: list[Jogo] = []
    for carrinho in carrinhos.listar():
        if carrinho.modalidade in familia:
            jogos.extend(carrinho.jogos)
    return montar_estatisticas(modalidade, oficiais, jogos)


def obter_carrinho_query(
    carrinhos: CarrinhosPort,
    carrinho_id: int,
) -> CarrinhoSalvo:
    item = carrinhos.obter(int(carrinho_id))
    if item is None:
        raise KeyError("carrinho não encontrado")
    return item


def listar_favoritos_query(
    favoritos: FavoritosPort,
    modalidade: str | None = None,
) -> list[ApostaFavorita]:
    chave = str(modalidade).strip() if modalidade else None
    return favoritos.listar_favoritos(chave or None)


def parsear_csv_query(
    arquivos: ArquivoJogosPort,
    modalidade: Modalidade,
    texto: str,
    origem: str,
    existentes: list[Jogo] | None = None,
) -> dict[str, Any]:
    if not texto.strip():
        raise ValueError("envie o conteúdo da planilha")
    leitura = arquivos.ler_texto(texto, modalidade, origem=origem)
    validos, erros, avisos = validar_jogos(
        leitura.jogos, modalidade, existentes=existentes)
    return {
        "ok": True,
        "jogos": validos,
        "avisos": list(leitura.avisos) + avisos,
        "erros": list(leitura.erros) + erros,
        "ignorados": len(avisos),
    }


def conferir_query(
    modalidade: Modalidade,
    jogos: list[Jogo],
    dezenas: list[int],
    *,
    dezenas2: list[int] | None = None,
    mes: int | None = None,
    time: int | None = None,
    time_nome: str | None = None,
    trevos: list[int] | None = None,
    rateio: list[dict[str, Any]] | None = None,
    cotas: int = 1,
    premio_atual: object = None,
    concurso: int | None = None,
    medias: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    saida = conferir_jogos(
        jogos,
        modalidade,
        dezenas,
        dezenas2=dezenas2,
        mes=mes,
        time=time,
        time_nome=time_nome,
        trevos=trevos,
        rateio=rateio_de_json(rateio),
        cotas=max(1, int(cotas or 1)),
    )
    premio = parse_reais(premio_atual)
    medias_base = _medias_para_regras(medias, rateio)
    aplicadas, regras = aplicar_regras_premio(
        medias_base, premio, modalidade, concurso)
    saida["regras"] = regras
    saida["medias_projecao"] = aplicadas
    saida["concurso"] = concurso
    return saida


def estimar_query(
    resultados: ResultadoLoteriaPort,
    modalidade: Modalidade,
    jogos: list[Jogo],
    *,
    quantidade: int = 10,
    ultimo: int | None = None,
    premio_atual: object = None,
    cotas: int = 1,
    cache: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    if not jogos:
        raise ValueError(
            "marque as dezenas no volante ou coloque jogos no carrinho")
    hist = resultados.historico(
        modalidade, quantidade, ultimo, cache=cache)
    premio = parse_reais(premio_atual)
    cotas = max(1, int(cotas or 1))
    recente = hist["resultados"][0]
    ultimo_sorteado = int(recente.numero or hist["ultimo"])
    concurso_atual = concurso_atual_da_serie(ultimo_sorteado, recente.proximo)
    modalidade_calc = modalidade_para_concurso(
        modalidade,
        concurso_atual,
        data_ultimo=recente.data,
        data_proximo=recente.data_proximo,
    )
    medias, regras = aplicar_regras_premio(
        hist["medias"], premio, modalidade_calc, concurso_atual)
    regras["ultimo_sorteado"] = ultimo_sorteado
    regras["concurso_atual"] = concurso_atual
    regras["concurso_especial"] = modalidade_calc.especial
    estimativas = [
        estimar_volante(jogo, modalidade, medias, hist["resultados"], 1)
        for jogo in jogos
    ]
    contempladas = [
        item for item in estimativas if item.get("contemplado_ultimo")
    ]
    teorico = sum(item["teorico"]["total"] for item in contempladas)
    projetado = sum(float(item.get("projetado") or 0) for item in contempladas)
    realizados = [
        item["realizado"]["media"] for item in contempladas if item.get("realizado")
    ]
    return {
        "ok": True,
        "ultimo": ultimo_sorteado,
        "ultimo_sorteado": ultimo_sorteado,
        "concurso_atual": concurso_atual,
        "modalidade_calculo": modalidade_calc.chave,
        "pedidos": hist["pedidos"],
        "usados": hist["usados"],
        "concursos": hist["concursos"],
        "faltando": hist["faltando"],
        "medias": medias,
        "regras": regras,
        "resultados": [resultado_json(r) for r in hist["resultados"]],
        "premio_atual": premio,
        "premio_atual_formatado": formatar_reais(premio) if premio else None,
        "cotas": cotas,
        "estimativas": contempladas,
        "total_teorico": teorico,
        "total_teorico_formatado": formatar_reais(teorico),
        "total_projetado": projetado,
        "total_projetado_formatado": formatar_reais(projetado),
        "total_realizado": sum(realizados) if realizados else 0.0,
        "total_realizado_formatado": formatar_reais(
            sum(realizados) if realizados else 0.0),
    }


def buscar_resultado_query(
    resultados: ResultadoLoteriaPort,
    modalidade: Modalidade,
    numero: int | None,
) -> dict[str, Any]:
    return resultado_json(resultados.buscar(modalidade, numero))


def simular_query(
    modalidade: Modalidade,
    jogos: list[Jogo],
    *,
    teimosinha: int = 0,
    cotas: int = 1,
) -> dict[str, Any]:
    if not jogos:
        raise ValueError("o carrinho está vazio")
    resultados = simular_jogos(jogos, modalidade)
    teimosinha = int(teimosinha or 0)
    cotas = max(1, int(cotas or 1))
    preco = sum(item.preco for item in resultados)
    total = custo_com_teimosinha(preco, teimosinha)
    por_pessoa = valor_por_cota(total, cotas)
    return {
        "ok": True,
        "linhas": [
            linha_simulacao(i, item, modalidade).strip()
            for i, item in enumerate(resultados, start=1)
        ],
        "subtotal": formatar_reais(preco),
        "total": formatar_reais(total),
        "cotas": cotas,
        "por_cota": formatar_reais(por_pessoa),
        "chance_premio": formatar_chance(
            chance_conjunto([i.p_qualquer for i in resultados])),
        "chance_max": formatar_chance(
            chance_conjunto([i.p_maximo for i in resultados])),
        "acertos_maximo": resultados[0].acertos_maximo,
        "teimosinha": teimosinha,
        "quantidade": len(jogos),
    }


def gerar_surpresinha_query(
    modalidade: Modalidade,
    dezenas: int,
    quantidade: int,
    existentes: list[Jogo],
) -> list[Jogo]:
    usados = {chave_jogo(j, modalidade) for j in existentes}
    return gerar_jogos(
        modalidade, [Configuracao(dezenas, quantidade)], vistos=usados)


def completar_surpresinhas_query(
    modalidade: Modalidade,
    existentes: list[Jogo],
    *,
    teto: float,
    modo: str,
    quantidade: int | None = None,
    teimosinha: int = 0,
) -> dict[str, Any]:
    saida = completar_com_surpresinhas(
        existentes,
        modalidade,
        teto=teto,
        modo=modo,
        quantidade=quantidade,
        teimosinha=teimosinha,
    )
    total = float(saida["total"])
    return {
        **saida,
        "total_formatado": formatar_reais(total),
        "teto_formatado": formatar_reais(float(saida["teto"])),
    }


def _medias_para_regras(
    brutas: list[dict[str, Any]] | None,
    rateio: list[dict[str, Any]] | None,
) -> list[dict[str, Any]]:
    if brutas:
        saida = []
        for item in brutas:
            saida.append({
                "faixa": int(item.get("faixa") or 0),
                "descricao": str(item.get("descricao") or ""),
                "ganhadores_medio": float(item.get("ganhadores_medio") or 0),
                "ganhadores_inteiro": ganhadores_inteiro(
                    item.get("ganhadores_inteiro", item.get("ganhadores_medio"))),
                "fatia_pct": float(item.get("fatia_pct") or 0),
            })
        return saida
    saida = []
    for item in rateio or []:
        ganhadores = int(item.get("ganhadores")
                         or item.get("numeroDeGanhadores") or 0)
        saida.append({
            "faixa": int(item.get("faixa") or 0),
            "descricao": str(item.get("descricao") or item.get("descricaoFaixa") or ""),
            "ganhadores_medio": float(ganhadores),
            "ganhadores_inteiro": ganhadores,
            "fatia_pct": 0.0,
        })
    return saida
