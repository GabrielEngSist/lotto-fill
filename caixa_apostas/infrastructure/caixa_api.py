"""Adaptador HTTP da API pública de resultados da Caixa."""

from __future__ import annotations

import json
import re
import unicodedata
import urllib.error
import urllib.request
from typing import Any

from caixa_apostas.domain.conferencia import ResultadoOficial, media_das_faixas, resultado_de_json
from caixa_apostas.domain.modalidade import MESES, Modalidade
from caixa_apostas.domain.premio.tipos import FaixaRateio
from caixa_apostas.infrastructure import resultados_sqlite

API_NUMERO = "https://servicebus3.caixa.gov.br/portaldeloterias/api/{slug}/{numero}"
API_NUMERO_2 = "https://servicebus2.caixa.gov.br/portaldeloterias/api/{slug}/{numero}"
API_ULTIMO = "https://servicebus3.caixa.gov.br/portaldeloterias/api/{slug}"
API_ULTIMO_2 = "https://servicebus2.caixa.gov.br/portaldeloterias/api/{slug}"

_RESULTADO_CACHE: dict[tuple[str, int], ResultadoOficial] = {}

API_NUMERO = "https://servicebus3.caixa.gov.br/portaldeloterias/api/{slug}/{numero}"
API_NUMERO_2 = "https://servicebus2.caixa.gov.br/portaldeloterias/api/{slug}/{numero}"
API_ULTIMO = "https://servicebus3.caixa.gov.br/portaldeloterias/api/{slug}"
API_ULTIMO_2 = "https://servicebus2.caixa.gov.br/portaldeloterias/api/{slug}"

_RESULTADO_CACHE: dict[tuple[str, int], ResultadoOficial] = {}


class CaixaResultadoAdapter:
    def buscar(
        self,
        modalidade: Modalidade,
        numero: int | None = None,
        timeout: float = 12.0,
    ) -> ResultadoOficial:
        return buscar_resultado(modalidade, numero, timeout)

    def historico(
        self,
        modalidade: Modalidade,
        quantidade: int,
        ultimo: int | None = None,
        timeout: float = 12.0,
        cache: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        return buscar_historico(modalidade, quantidade, ultimo, timeout, cache)

    def listar_locais(self, modalidade: Modalidade) -> list[ResultadoOficial]:
        return resultados_sqlite.listar(modalidade.api_slug)


def _lembrar(slug: str, numero: int, resultado: ResultadoOficial) -> None:
    _RESULTADO_CACHE[(slug, numero)] = resultado
    resultados_sqlite.gravar(slug, resultado)


def _recuperar(slug: str, numero: int) -> ResultadoOficial | None:
    guardado = _RESULTADO_CACHE.get((slug, numero))
    if guardado is not None and guardado.encontrado:
        return guardado
    disco = resultados_sqlite.obter(slug, numero)
    if disco is not None:
        _RESULTADO_CACHE[(slug, numero)] = disco
    return disco


def buscar_resultado(
    modalidade: Modalidade,
    numero: int | None = None,
    timeout: float = 12.0,
) -> ResultadoOficial:
    if numero is not None and numero < 1:
        return ResultadoOficial(False, aviso="informe um número de concurso válido")
    if numero is not None:
        guardado = _recuperar(modalidade.api_slug, numero)
        if guardado is not None and guardado.encontrado:
            return guardado
    bruto = _baixar_json(modalidade.api_slug, numero, timeout)
    if bruto is None:
        return ResultadoOficial(
            False,
            numero=numero,
            aviso="a Caixa ainda não publicou este concurso. Marque o resultado no volante reservado.",
        )
    saida = _parsear_oficial(bruto, numero or 0)
    if saida.encontrado and saida.numero:
        _lembrar(modalidade.api_slug, saida.numero, saida)
    return saida


def _absorver_cache(modalidade: Modalidade, cache: list[dict[str, Any]] | None) -> None:
    for item in cache or []:
        res = resultado_de_json(item)
        if res.encontrado and res.numero:
            _lembrar(modalidade.api_slug, res.numero, res)


def buscar_historico(
    modalidade: Modalidade,
    quantidade: int,
    ultimo: int | None = None,
    timeout: float = 12.0,
    cache: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    n = max(1, min(40, int(quantidade or 10)))
    _absorver_cache(modalidade, cache)
    if ultimo is None:
        atual = buscar_resultado(modalidade, None, timeout)
        if not atual.encontrado or not atual.numero:
            raise ValueError(
                "não achei o último concurso desta modalidade na Caixa")
        ultimo = atual.numero
    resultados: list[ResultadoOficial] = []
    faltando: list[int] = []
    for numero in range(ultimo, ultimo - n, -1):
        if numero < 1:
            break
        item = buscar_resultado(modalidade, numero, timeout)
        if item.encontrado:
            resultados.append(item)
        else:
            faltando.append(numero)
    if not resultados:
        raise ValueError("não trouxe nenhum concurso da série pedida")
    medias = media_das_faixas(resultados)
    return {
        "ok": True,
        "ultimo": ultimo,
        "pedidos": n,
        "usados": len(resultados),
        "concursos": [r.numero for r in resultados],
        "faltando": faltando,
        "medias": medias,
        "resultados": resultados,
    }


def _baixar_json(slug: str, numero: int | None, timeout: float) -> dict[str, Any] | None:
    if numero is None:
        urls = [
            API_ULTIMO.format(slug=slug),
            f"{API_ULTIMO.format(slug=slug)}/",
            API_ULTIMO_2.format(slug=slug),
            f"{API_ULTIMO_2.format(slug=slug)}/",
        ]
    else:
        urls = [
            API_NUMERO.format(slug=slug, numero=numero),
            API_NUMERO_2.format(slug=slug, numero=numero),
        ]
    headers = {
        "User-Agent": "Mozilla/5.0 (caixa-apostas)",
        "Accept": "application/json",
    }
    for url in urls:
        pedido = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(pedido, timeout=timeout) as resp:
                dados = json.load(resp)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
            continue
        if isinstance(dados, dict) and _lista_ints(dados.get("listaDezenas")):
            return dados
    return None


def _parsear_oficial(dados: dict[str, Any], pedido: int) -> ResultadoOficial:
    dezenas = _lista_ints(dados.get("listaDezenas"))
    dezenas2 = _lista_ints(dados.get("listaDezenasSegundoSorteio"))
    trevos = _lista_ints(dados.get("trevosSorteados"))
    time_nome = _texto(dados.get("nomeTimeCoracaoMesSorte"))
    mes = _mes_do_texto(time_nome) if time_nome else None
    rateio = []
    for item in dados.get("listaRateioPremio") or []:
        if not isinstance(item, dict):
            continue
        rateio.append(
            FaixaRateio(
                faixa=int(item.get("faixa") or 0),
                descricao=str(item.get("descricaoFaixa") or "").strip(),
                ganhadores=int(item.get("numeroDeGanhadores") or 0),
                valor=float(item.get("valorPremio") or 0),
            )
        )
    numero = _int_ou_none(dados.get("numero")) or pedido
    return ResultadoOficial(
        encontrado=True,
        numero=numero,
        data=_texto(dados.get("dataApuracao")),
        dezenas=dezenas,
        dezenas2=dezenas2,
        mes=mes,
        time_nome=time_nome if time_nome and mes is None else None,
        trevos=trevos,
        rateio=rateio,
        proximo=_int_ou_none(dados.get("numeroConcursoProximo")),
        data_proximo=_texto(dados.get("dataProximoConcurso")),
    )


def _mes_do_texto(texto: str) -> int | None:
    palavra = re.split(r"[\s/,]+", _sem_acento(texto).strip().lower())[0]
    return MESES.get(palavra) or MESES.get(palavra[:3] if len(palavra) >= 3 else palavra)


def _sem_acento(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _lista_ints(valor: object) -> list[int]:
    if not isinstance(valor, list):
        return []
    saida: list[int] = []
    for item in valor:
        n = _int_ou_none(item)
        if n is not None:
            saida.append(n)
    return saida


def _int_ou_none(valor: object) -> int | None:
    try:
        return int(str(valor).strip())
    except (TypeError, ValueError):
        return None


def _texto(valor: object) -> str | None:
    if valor is None:
        return None
    texto = str(valor).strip()
    return texto or None
