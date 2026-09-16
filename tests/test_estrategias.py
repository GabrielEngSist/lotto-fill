from abc import ABC

from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.domain.premio import estrategia_da
from caixa_apostas.domain.premio.interface import EstrategiaCalculo
from caixa_apostas.domain.premio.lotofacil import EstrategiaLotofacil
from caixa_apostas.domain.premio.tipos import ContextoCalculo, FaixaRateio
from caixa_apostas.domain.modalidade import listar_modalidades, obter_modalidade

SORTEIO_3230 = [1, 3, 4, 5, 6, 9, 10, 11, 12, 13, 16, 19, 20, 21, 22]
RATEIO_11 = [FaixaRateio(5, "11 acertos", 1, 6.0)]
MEDIAS_LOTO = [
    {"descricao": "11 acertos", "ganhadores_medio": 1000.9},
    {"descricao": "12 acertos", "ganhadores_medio": 100.2},
    {"descricao": "13 acertos", "ganhadores_medio": 10.8},
    {"descricao": "14 acertos", "ganhadores_medio": 5.1},
    {"descricao": "15 acertos", "ganhadores_medio": 2.9},
]


def _jogo(dezenas):
    return Jogo(
        identificador="".join(f"{n:02d}" for n in dezenas),
        dezenas=list(dezenas),
        linha=1,
        extras={},
    )


def test_interface_e_registro_por_modalidade():
    assert issubclass(EstrategiaLotofacil, EstrategiaCalculo)
    assert issubclass(EstrategiaCalculo, ABC)
    try:
        EstrategiaCalculo()
    except TypeError:
        pass
    else:
        raise AssertionError("a interface não deve ser instanciável")
    for modalidade in listar_modalidades():
        estrategia = estrategia_da(modalidade)
        assert isinstance(estrategia, EstrategiaCalculo)
        assert estrategia.chave == modalidade.chave


def test_lotofacil_calcular_11_acertos_fixo():
    jogo = _jogo([1, 3, 4, 5, 6, 9, 10, 11, 12, 13, 16, 2, 7, 8, 14])
    calc = EstrategiaLotofacil().calcular(
        3231,
        jogo,
        SORTEIO_3230,
        premio_atual=1_000_000,
        medias=MEDIAS_LOTO,
        rateio=RATEIO_11,
    )
    assert calc.concurso == 3231
    assert calc.acertos == 11
    assert calc.contemplado is True
    assert abs(calc.projetado - 7.0) < 1e-9
    assert calc.faixas[0].tipo_regra == "fixo"
    assert calc.faixas[0].regra
    assert calc.regras["arrecadacao"] > 1_000_000


def test_reverso_arrecadacao_lotofacil_e_mega():
    from caixa_apostas.domain.premio import aplicar_regras_premio
    saida, regras = aplicar_regras_premio(MEDIAS_LOTO, 1_000_000, "lotofacil", 3231)
    pago_fixo = 1000 * 7 + 100 * 14 + 10 * 35
    restante = 1_000_000 / 0.62
    assert abs(regras["restante"] - restante) < 0.01
    assert abs(regras["premio_bruto"] - (restante + pago_fixo)) < 0.01
    assert abs(regras["arrecadacao"] - regras["premio_bruto"] / 0.4379) < 0.01
    f15 = next(m for m in saida if m["descricao"] == "15 acertos")
    assert abs(f15["fatia_media"] - 1_000_000) < 0.01
    mega, regras_m = aplicar_regras_premio(
        [
            {"descricao": "6 acertos", "ganhadores_medio": 1},
            {"descricao": "5 acertos", "ganhadores_medio": 10},
            {"descricao": "4 acertos", "ganhadores_medio": 100},
        ],
        40_000_000,
        "mega-sena",
        2801,
    )
    assert abs(regras_m["premio_bruto"] - 40_000_000 / 0.40) < 0.01
    assert abs(regras_m["arrecadacao"] - regras_m["premio_bruto"] / 0.4379) < 0.01
    f5 = next(m for m in mega if m["descricao"] == "5 acertos")
    assert abs(f5["fatia_media"] - regras_m["premio_bruto"] * 0.13) < 0.01


def test_independencia_e_virada_fatias():
    from caixa_apostas.domain.premio import aplicar_regras_premio
    saida, regras = aplicar_regras_premio(MEDIAS_LOTO, 1_000_000, "lotofacil-independencia", 3780)
    assert abs(regras["restante"] - 1_000_000 / 0.87) < 0.01
    f15 = next(m for m in saida if m["descricao"] == "15 acertos")
    assert abs(f15["fatia_media"] - 1_000_000) < 0.01
    mega, regras_v = aplicar_regras_premio(
        [
            {"descricao": "6 acertos", "ganhadores_medio": 1},
            {"descricao": "5 acertos", "ganhadores_medio": 10},
            {"descricao": "4 acertos", "ganhadores_medio": 100},
        ],
        40_000_000,
        "mega-da-virada",
        2800,
    )
    assert abs(regras_v["premio_bruto"] - 40_000_000 / 0.90) < 0.01
    f6 = next(m for m in mega if m["descricao"] == "6 acertos")
    assert abs(f6["fatia_media"] - 40_000_000) < 0.01


def test_calcular_contexto_e_nao_contemplado():
    loto = obter_modalidade("lotofacil")
    miss = _jogo([1, 3, 4, 5, 6, 9, 10, 11, 12, 13, 2, 7, 8, 14, 15])
    calc = estrategia_da(loto).calcular_contexto(
        ContextoCalculo(
            concurso=3230,
            jogo=miss,
            sorteadas=SORTEIO_3230,
            modalidade=loto,
            premio_atual=1_000_000,
            medias=MEDIAS_LOTO,
            rateio=RATEIO_11,
        )
    )
    assert calc.acertos == 10
    assert calc.contemplado is False
    assert calc.projetado == 0.0
