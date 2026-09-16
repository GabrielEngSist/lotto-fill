from caixa_apostas.domain.conferencia import (
    FaixaRateio,
    ResultadoOficial,
    _qtd_desdobrada,
    aplicar_cotas,
    aplicar_premio_atual,
    conferir_jogos,
    estimar_volante,
    media_das_faixas,
    parse_reais,
)
from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.domain.modalidade import obter_modalidade


def _jogo(dezenas, extras=None):
    return Jogo(
        identificador="".join(f"{n:02d}" for n in dezenas),
        dezenas=list(dezenas),
        linha=1,
        extras=extras or {},
    )


RATEIO_LOTO = [
    FaixaRateio(1, "15 acertos", 4, 1_277_086.76),
    FaixaRateio(2, "14 acertos", 586, 1316.60),
    FaixaRateio(3, "13 acertos", 15883, 30.0),
    FaixaRateio(4, "12 acertos", 184205, 12.0),
    FaixaRateio(5, "11 acertos", 967542, 6.0),
]

SORTEIO_3230 = [1, 3, 4, 5, 6, 9, 10, 11, 12, 13, 16, 19, 20, 21, 22]


def test_desdobramento_16_com_15():
    assert _qtd_desdobrada(15, 16, 15, 15) == 1
    assert _qtd_desdobrada(15, 16, 15, 14) == 15
    assert _qtd_desdobrada(15, 16, 15, 13) == 0


def test_lotofacil_11_acertos_simples():
    loto = obter_modalidade("lotofacil")
    jogo = _jogo([1, 3, 4, 5, 6, 9, 10, 11, 12, 13, 16] + [2, 7, 8, 14])
    saida = conferir_jogos([jogo], loto, SORTEIO_3230, rateio=RATEIO_LOTO)
    assert saida["jogos"][0]["acertos"] == 11
    assert saida["total"] == 6.0
    faixa11 = next(f for f in saida["resumo_faixas"]
                   if f["descricao"] == "11 acertos")
    assert faixa11["quantidade"] == 1
    assert faixa11["total_formatado"] == "R$ 6,00"


def test_lotofacil_expandido_15_acertos():
    loto = obter_modalidade("lotofacil")
    jogo = _jogo(SORTEIO_3230 + [25])
    saida = conferir_jogos([jogo], loto, SORTEIO_3230, rateio=RATEIO_LOTO)
    assert saida["jogos"][0]["acertos"] == 15
    assert saida["total"] == 1_277_086.76 + 15 * 1316.60
    q15 = next(f for f in saida["resumo_faixas"]
               if f["descricao"] == "15 acertos")
    q14 = next(f for f in saida["resumo_faixas"]
               if f["descricao"] == "14 acertos")
    assert q15["quantidade"] == 1
    assert q14["quantidade"] == 15


def test_sem_rateio_so_acertos():
    loto = obter_modalidade("lotofacil")
    jogo = _jogo(list(range(1, 16)))
    saida = conferir_jogos([jogo], loto, list(range(1, 16)))
    assert saida["tem_rateio"] is False
    assert saida["jogos"][0]["acertos"] == 15
    assert saida["premiados"] == 1
    assert saida["total"] == 0.0


def test_dia_de_sorte_mes():
    dia = obter_modalidade("dia-de-sorte")
    sorteio = [1, 7, 8, 9, 11, 19, 26]
    rateio = [
        FaixaRateio(4, "4 acertos", 1, 5.0),
        FaixaRateio(5, "Mês da Sorte", 1, 2.5),
    ]
    jogo = _jogo(sorteio[:4] + [2, 3, 4], extras={"mes": 11})
    saida = conferir_jogos([jogo], dia, sorteio, mes=11, rateio=rateio)
    descricoes = {p["descricao"] for p in saida["jogos"][0]["premios"]}
    assert "4 acertos" in descricoes
    assert "Mês da Sorte" in descricoes
    assert saida["total"] == 7.5


def test_media_e_estimativa_sem_rede():
    loto = obter_modalidade("lotofacil")
    r1 = ResultadoOficial(
        True, 1, dezenas=SORTEIO_3230, rateio=RATEIO_LOTO,
    )
    r2 = ResultadoOficial(
        True, 2, dezenas=SORTEIO_3230, rateio=[
            FaixaRateio(1, "15 acertos", 0, 0.0),
            FaixaRateio(2, "14 acertos", 400, 2000.0),
            FaixaRateio(3, "13 acertos", 10000, 30.0),
            FaixaRateio(4, "12 acertos", 200000, 12.0),
            FaixaRateio(5, "11 acertos", 900000, 6.0),
        ],
    )
    medias = media_das_faixas([r1, r2])
    f11 = next(m for m in medias if m["descricao"] == "11 acertos")
    assert abs(f11["ganhadores_medio"] - (967542 + 900000) / 2) < 1
    assert 0 < f11["fatia_pct"] < 1
    jogo = _jogo(list(range(1, 16)))
    est = estimar_volante(jogo, loto, medias, [r1, r2])
    assert est["teorico"]["total"] > 0
    assert est["realizado"]["concursos"] == 2
    cheio = _jogo(SORTEIO_3230)
    aplicado = aplicar_premio_atual(medias, 1_000_000)
    est_hit = estimar_volante(cheio, loto, aplicado, [r1, r2])
    assert est_hit["realizado"]["linhas"]
    assert est_hit["projetado"] > 0
    f15 = next(m for m in aplicado if m["descricao"] == "15 acertos")
    linha15 = next(l for l in est_hit["realizado"]
                   ["linhas"] if l["descricao"] == "15 acertos")
    assert abs(linha15["projetado"] -
               linha15["quantidade"] * f15["premio_medio"]) < 0.01
    miss = _jogo([2, 7, 8, 14, 15, 17, 18, 23, 24, 25] + SORTEIO_3230[:5])
    est_miss = estimar_volante(miss, loto, aplicado, [r1, r2])
    assert est_miss["realizado"]["linhas"] == []
    contempladas = [
        item for item in (est_hit, est_miss)
        if (item.get("realizado") or {}).get("linhas")
    ]
    assert contempladas == [est_hit]
    assert parse_reais("1.500.000,00") == 1_500_000
    assert parse_reais("1500000") == 1_500_000
    orig = next(m for m in medias if m["descricao"] == "15 acertos")
    assert abs(f15["fatia_media"] - 1_000_000 * orig["fatia_pct"]) < 0.01
    assert f15["premio_se_entrar"] == f15["fatia_media"] / \
        (orig["ganhadores_medio"] + 1)
    por_cota = aplicar_cotas(aplicado, 4)
    c15 = next(m for m in por_cota if m["descricao"] == "15 acertos")
    assert abs(c15["premio_medio"] - f15["premio_medio"] / 4) < 1e-9
    assert abs(c15["premio_se_entrar"] - f15["premio_se_entrar"] / 4) < 1e-9
    c11 = next(m for m in por_cota if m["descricao"] == "11 acertos")
    f11_app = next(m for m in aplicado if m["descricao"] == "11 acertos")
    assert abs(c11["premio_medio"] - float(f11_app["premio_medio"]) / 4) < 1e-9


def test_premio_medio_ponderado_e_jogos_iguais():
    loto = obter_modalidade("lotofacil")
    r1 = ResultadoOficial(True, 1, dezenas=SORTEIO_3230, rateio=[
        FaixaRateio(5, "11 acertos", 1, 100.0),
        FaixaRateio(4, "12 acertos", 1, 10.0),
    ])
    r2 = ResultadoOficial(True, 2, dezenas=SORTEIO_3230, rateio=[
        FaixaRateio(5, "11 acertos", 9, 10.0),
        FaixaRateio(4, "12 acertos", 1, 10.0),
    ])
    medias = media_das_faixas([r1, r2])
    f11 = next(m for m in medias if m["descricao"] == "11 acertos")
    assert abs(f11["premio_medio"] - 19.0) < 1e-9
    assert abs(f11["premio_total"] - 190.0) < 1e-9
    assert f11["ganhadores_total"] == 10
    iguais = [1, 3, 4, 5, 6, 9, 10, 11, 12, 13, 16, 2, 7, 8, 14]
    est_a = estimar_volante(_jogo(iguais), loto, medias, [r1, r2])
    est_b = estimar_volante(_jogo(list(iguais)), loto, medias, [r1, r2])
    assert est_a["projetado"] == est_b["projetado"]
    linha = next(l for l in est_a["realizado"]["linhas"]
                 if l["descricao"] == "11 acertos")
    assert abs(linha["projetado"] - linha["quantidade"] * 19.0) < 1e-9


def test_ganhadores_piso_e_regras_lotofacil():
    from caixa_apostas.regras_premio import aplicar_regras_premio, ganhadores_inteiro
    assert ganhadores_inteiro(4.9) == 4
    assert ganhadores_inteiro(4.0) == 4
    assert ganhadores_inteiro(0.7) == 0
    medias = [
        {"descricao": "11 acertos", "ganhadores_medio": 1000.9},
        {"descricao": "12 acertos", "ganhadores_medio": 100.2},
        {"descricao": "13 acertos", "ganhadores_medio": 10.8},
        {"descricao": "14 acertos", "ganhadores_medio": 5.1},
        {"descricao": "15 acertos", "ganhadores_medio": 2.9},
    ]
    saida, regras = aplicar_regras_premio(medias, 1_000_000, "lotofacil", 3231)
    pago_fixo = 1000 * 7 + 100 * 14 + 10 * 35
    restante = 1_000_000 / 0.62
    premio_bruto = restante + pago_fixo
    f11 = next(m for m in saida if m["descricao"] == "11 acertos")
    assert f11["premio_medio"] == 7.0
    assert f11["ganhadores_inteiro"] == 1000
    assert f11["tipo_regra"] == "fixo"
    por_cota = aplicar_cotas(saida, 12)
    c11 = next(m for m in por_cota if m["descricao"] == "11 acertos")
    assert abs(c11["premio_medio"] - 7.0 / 12) < 1e-9
    f14 = next(m for m in saida if m["descricao"] == "14 acertos")
    assert abs(f14["premio_medio"] - restante * 0.13 / 5) < 0.01
    f15 = next(m for m in saida if m["descricao"] == "15 acertos")
    assert abs(f15["premio_medio"] - 1_000_000 / 2) < 0.01
    assert abs(regras["arrecadacao"] - premio_bruto / 0.4379) < 0.01
    assert regras["final_0"] is False
    saida0, regras0 = aplicar_regras_premio(
        medias, 1_000_000, "lotofacil", 3230)
    f15_0 = next(m for m in saida0 if m["descricao"] == "15 acertos")
    assert abs(f15_0["premio_medio"] - 1_000_000 / 2) < 0.01
    assert abs(regras0["restante"] - 1_000_000 / 0.72) < 0.01
    assert regras0["final_0"] is True
    iguais = [1, 3, 4, 5, 6, 9, 10, 11, 12, 13, 16, 2, 7, 8, 14]
    loto = obter_modalidade("lotofacil")
    r = ResultadoOficial(True, 1, dezenas=SORTEIO_3230, rateio=[
        FaixaRateio(5, "11 acertos", 1, 7.0),
    ])
    est_a = estimar_volante(_jogo(iguais), loto, saida, [r])
    est_b = estimar_volante(_jogo(list(iguais)), loto, saida, [r])
    assert est_a["projetado"] == est_b["projetado"]
    linha11 = next(l for l in est_a["realizado"]["linhas"]
                   if l["descricao"] == "11 acertos")
    assert abs(linha11["premio_medio"] - 7.0) < 1e-9
    assert abs(linha11["projetado"] - 7.0) < 1e-9
    miss = ResultadoOficial(
        True, 2,
        dezenas=[15, 17, 18, 19, 20, 21, 22, 23, 24, 25, 1, 2, 7, 8, 14],
        rateio=[FaixaRateio(5, "11 acertos", 1, 7.0)],
    )
    est_serie = estimar_volante(_jogo(iguais), loto, saida, [r] + [miss] * 9)
    assert est_serie["contemplado_ultimo"] is True
    linha_serie = next(l for l in est_serie["realizado"]["linhas"]
                       if l["descricao"] == "11 acertos")
    assert linha_serie["quantidade"] == 1
    assert abs(linha_serie["projetado"] - 7.0) < 1e-9
    est_nao = estimar_volante(_jogo(iguais), loto, saida, [miss, r])
    assert est_nao["contemplado_ultimo"] is False
    assert not (est_nao.get("realizado") or {}).get("linhas")


def test_nao_contemplado_abaixo_da_faixa():
    loto = obter_modalidade("lotofacil")
    jogo = _jogo([1, 3, 4, 5, 6, 9, 10, 11, 12, 13] + [2, 7, 8, 14, 15])
    saida = conferir_jogos([jogo], loto, SORTEIO_3230, rateio=RATEIO_LOTO)
    assert saida["jogos"][0]["acertos"] == 10
    assert saida["jogos"][0]["contemplado"] is False
    assert not any(p["quantidade"] for p in saida["jogos"][0]["premios"])


def test_carrinho_vazio():
    loto = obter_modalidade("lotofacil")
    try:
        conferir_jogos([], loto, SORTEIO_3230)
    except ValueError as exc:
        assert "vazio" in str(exc)
    else:
        raise AssertionError("esperava ValueError")


def test_resultado_json_ida_e_volta():
    from caixa_apostas.domain.conferencia import resultado_de_json, resultado_json
    original = ResultadoOficial(
        True, 3779, data="03/09/2026", dezenas=list(range(1, 16)),
        rateio=[FaixaRateio(5, "11 acertos", 1, 7.0)],
        proximo=3780, data_proximo="15/09/2026",
    )
    copia = resultado_de_json(resultado_json(original))
    assert copia.numero == 3779
    assert copia.proximo == 3780
    assert copia.data_proximo == "15/09/2026"
    assert copia.rateio[0].valor == 7.0


def test_historico_reusa_cache_sem_rede(monkeypatch):
    from caixa_apostas.domain.conferencia import resultado_json
    from caixa_apostas.infrastructure import caixa_api
    caixa_api._RESULTADO_CACHE.clear()
    loto = obter_modalidade("lotofacil")

    def boom(*_a, **_k):
        raise AssertionError("não deveria consultar a Caixa")

    monkeypatch.setattr(caixa_api, "_baixar_json", boom)
    cache = [
        resultado_json(ResultadoOficial(
            True, 10, dezenas=list(range(1, 16)),
            rateio=[FaixaRateio(5, "11 acertos", 1, 7.0)],
            proximo=11, data_proximo="02/01/2026",
        )),
        resultado_json(ResultadoOficial(
            True, 9, dezenas=list(range(1, 16)),
            rateio=[FaixaRateio(5, "11 acertos", 2, 7.0)],
        )),
    ]
    hist = caixa_api.buscar_historico(loto, 2, 10, cache=cache)
    assert hist["usados"] == 2
    assert hist["concursos"] == [10, 9]


def test_sqlite_guarda_concurso_passado(monkeypatch, tmp_path):
    from caixa_apostas.infrastructure import caixa_api
    loto = obter_modalidade("lotofacil")
    payload = {
        "listaDezenas": [f"{n:02d}" for n in range(1, 16)],
        "listaRateioPremio": [
            {"faixa": 5, "descricaoFaixa": "11 acertos",
                "numeroDeGanhadores": 1, "valorPremio": 7},
        ],
        "numero": 12,
        "dataApuracao": "01/01/2026",
    }

    def uma_vez(slug, numero, timeout=12.0):
        assert numero == 12
        return payload

    monkeypatch.setattr(caixa_api, "_baixar_json", uma_vez)
    primeiro = caixa_api.buscar_resultado(loto, 12)
    assert primeiro.encontrado and primeiro.numero == 12
    assert (tmp_path / "resultados.sqlite").is_file()

    caixa_api._RESULTADO_CACHE.clear()

    def boom(*_a, **_k):
        raise AssertionError("não deveria consultar a Caixa")

    monkeypatch.setattr(caixa_api, "_baixar_json", boom)
    segundo = caixa_api.buscar_resultado(loto, 12)
    assert segundo.numero == 12
    assert segundo.dezenas == list(range(1, 16))


def test_estimar_usa_concurso_atual_independencia():
    from caixa_apostas.application.queries import estimar_query
    loto = obter_modalidade("lotofacil")
    recente = ResultadoOficial(
        True, 3779, data="03/09/2026",
        dezenas=SORTEIO_3230,
        rateio=[FaixaRateio(5, "11 acertos", 1, 7.0)],
        proximo=3780, data_proximo="15/09/2026",
    )

    class Porta:
        def historico(self, modalidade, quantidade, ultimo=None, timeout=12.0, cache=None):
            return {
                "ultimo": 3779,
                "pedidos": 1,
                "usados": 1,
                "concursos": [3779],
                "faltando": [],
                "medias": [
                    {"descricao": "11 acertos", "ganhadores_medio": 1000.9},
                    {"descricao": "12 acertos", "ganhadores_medio": 100.2},
                    {"descricao": "13 acertos", "ganhadores_medio": 10.8},
                    {"descricao": "14 acertos", "ganhadores_medio": 5.1},
                    {"descricao": "15 acertos", "ganhadores_medio": 2.9},
                ],
                "resultados": [recente],
            }

    saida = estimar_query(
        Porta(), loto, [_jogo(list(range(1, 16)))],
        quantidade=1, ultimo=3779, premio_atual=1_000_000,
    )
    assert saida["ultimo_sorteado"] == 3779
    assert saida["concurso_atual"] == 3780
    assert saida["modalidade_calculo"] == "lotofacil-independencia"
    assert saida["regras"]["concurso"] == 3780
    assert abs(saida["regras"]["restante"] - 1_000_000 / 0.87) < 0.01
