from fastapi.testclient import TestClient

from caixa_apostas.presentation.api.app import app


def test_modalidades_http():
    cliente = TestClient(app)
    res = cliente.get("/api/modalidades")
    assert res.status_code == 200
    dados = res.json()
    assert isinstance(dados, list)
    chaves = {m["chave"] for m in dados}
    assert "lotofacil" in chaves
    assert "mega-sena" in chaves


def test_surpresinha_http():
    cliente = TestClient(app)
    res = cliente.post("/api/surpresinha", json={
        "modalidade": "lotofacil",
        "dezenas": 15,
        "quantidade": 1,
        "existentes": [],
    })
    assert res.status_code == 200
    jogos = res.json()["jogos"]
    assert len(jogos) == 1
    assert len(jogos[0]["dezenas"]) == 15


def test_completar_surpresinhas_http():
    cliente = TestClient(app)
    res = cliente.post("/api/completar-surpresinhas", json={
        "modalidade": "lotofacil",
        "jogos": [],
        "teto": 10,
        "modo": "valor",
        "teimosinha": 0,
    })
    assert res.status_code == 200
    dados = res.json()
    assert dados["quantidade"] == 2
    assert dados["total"] == "R$ 7,00"
    assert all(len(j["dezenas"]) == 15 for j in dados["jogos"])

    qtd = cliente.post("/api/completar-surpresinhas", json={
        "modalidade": "lotofacil",
        "jogos": dados["jogos"],
        "teto": 10,
        "modo": "quantidade",
        "quantidade": 8,
        "teimosinha": 0,
    })
    assert qtd.status_code == 200
    extra = qtd.json()
    assert extra["quantidade"] == 0
    assert extra["limitado_pelo_teto"] is True


def test_simular_vazio_http():
    cliente = TestClient(app)
    res = cliente.post("/api/simular", json={"modalidade": "lotofacil", "jogos": []})
    assert res.status_code == 400
    assert "vazio" in res.json()["erro"]


def test_vivo_e_docs():
    cliente = TestClient(app)
    assert cliente.post("/api/vivo").json() == {"ok": True}
    docs = cliente.get("/api/docs")
    assert docs.status_code == 200


def test_url_caixa_da_modalidade():
    from caixa_apostas.domain.modalidade import LOTOFACIL
    from caixa_apostas.presentation.web.json_api import url_caixa
    url = url_caixa(LOTOFACIL)
    assert url.startswith("https://www.loteriasonline.caixa.gov.br/")
    assert "lotofacil" in url
