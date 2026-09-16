from pathlib import Path

from caixa_apostas.web import (
    api_conferir,
    api_csv,
    api_modalidades,
    api_parse_csv,
    api_simular,
    api_surpresinha,
)


def test_modalidades_json():
    dados = api_modalidades()["dados"]
    chaves = {m["chave"] for m in dados}
    assert "lotofacil" in chaves
    assert "mega-sena" in chaves
    loto = next(m for m in dados if m["chave"] == "lotofacil")
    assert loto["min_dezenas"] == 15
    assert loto["cor"].startswith("#")


def test_surpresinha_e_simular():
    gerados = api_surpresinha(
        {"modalidade": "lotofacil", "dezenas": 15,
            "quantidade": 2, "existentes": []}
    )
    jogos = gerados["jogos"]
    assert len(jogos) == 2
    assert len(jogos[0]["dezenas"]) == 15
    sim = api_simular({"modalidade": "lotofacil",
                      "jogos": jogos, "teimosinha": 0, "cotas": 2})
    assert sim["quantidade"] == 2
    assert sim["cotas"] == 2
    assert sim["total"] == "R$ 7,00"
    assert sim["por_cota"] == "R$ 3,50"


def test_csv_download():
    jogo = {
        "identificador": "010203040506070809101112131415",
        "dezenas": list(range(1, 16)),
        "extras": {},
    }
    conteudo, nome = api_csv({"modalidade": "lotofacil", "jogos": [jogo]})
    assert nome.endswith(".csv")
    assert b"Numeros" in conteudo


def test_simular_carrinho_vazio():
    try:
        api_simular({"modalidade": "lotofacil", "jogos": []})
    except ValueError as exc:
        assert "vazio" in str(exc)
    else:
        raise AssertionError("esperava ValueError")


def test_conferir_via_api():
    jogo = {
        "identificador": "x",
        "dezenas": [1, 3, 4, 5, 6, 9, 10, 11, 12, 13, 16, 2, 7, 8, 14],
        "extras": {},
    }
    saida = api_conferir({
        "modalidade": "lotofacil",
        "jogos": [jogo],
        "dezenas": [1, 3, 4, 5, 6, 9, 10, 11, 12, 13, 16, 19, 20, 21, 22],
        "rateio": [
            {"faixa": 5, "descricao": "11 acertos", "ganhadores": 1, "valor": 6},
        ],
        "cotas": 2,
    })
    assert saida["total_formatado"] == "R$ 6,00"
    assert saida["por_cota"] == "R$ 3,00"
    assert saida["jogos"][0]["acertos"] == 11


def test_parse_csv_exemplo():
    texto = Path("exemplos/lotofacil.csv").read_text(encoding="utf-8")
    saida = api_parse_csv(
        {"modalidade": "lotofacil", "csv": texto, "nome": "lotofacil.csv"})
    assert saida["jogos"]
    assert all(len(j["dezenas"]) >= 15 for j in saida["jogos"])


def test_parse_csv_ignora_repetidas():
    dezenas = ",".join(str(n) for n in range(1, 16))
    texto = (
        "Jogo,D1,D2,D3,D4,D5,D6,D7,D8,D9,D10,D11,D12,D13,D14,D15\n"
        f"a,{dezenas}\n"
        f"b,{dezenas}\n"
    )
    saida = api_parse_csv(
        {"modalidade": "lotofacil", "csv": texto, "nome": "dup.csv"})
    assert len(saida["jogos"]) == 1
    assert saida["ignorados"] == 1
    de_novo = api_parse_csv({
        "modalidade": "lotofacil",
        "csv": texto,
        "nome": "dup.csv",
        "existentes": saida["jogos"],
    })
    assert de_novo["jogos"] == []
    assert de_novo["ignorados"] == 2
