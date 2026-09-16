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
