from caixa_apostas.application.commands import (
    excluir_favorito_command,
    salvar_favorito_command,
)
from caixa_apostas.domain.favorito import chave_aposta
from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.domain.modalidade import obter_modalidade
from caixa_apostas.infrastructure.carrinhos_sqlite import CarrinhosSqliteAdapter
from caixa_apostas.presentation.api.app import app
from fastapi.testclient import TestClient


def _jogo(n: int = 1) -> Jogo:
    dezenas = list(range(1, 16))
    dezenas[0] = n
    return Jogo(
        identificador="".join(f"{d:02d}" for d in dezenas),
        dezenas=dezenas,
        linha=1,
    )


def test_chave_aposta_bate_com_dezenas():
    assert chave_aposta(_jogo(1)) == "1-2-3-4-5-6-7-8-9-10-11-12-13-14-15"


def test_sqlite_favorito_nao_duplica(tmp_path):
    adapter = CarrinhosSqliteAdapter()
    modalidade = obter_modalidade("lotofacil")
    a = salvar_favorito_command(adapter, modalidade=modalidade, jogo=_jogo(1))
    b = salvar_favorito_command(adapter, modalidade=modalidade, jogo=_jogo(1))
    assert a.id == b.id
    assert len(adapter.listar_favoritos("lotofacil")) == 1
    outro = salvar_favorito_command(adapter, modalidade=modalidade, jogo=_jogo(2))
    assert outro.id != a.id
    assert len(adapter.listar_favoritos()) == 2
    excluir_favorito_command(adapter, a.id)
    assert len(adapter.listar_favoritos()) == 1


def test_favoritos_http(tmp_path):
    cliente = TestClient(app)
    jogo = {
        "identificador": "010203040506070809101112131415",
        "dezenas": list(range(1, 16)),
        "extras": {},
    }
    criar = cliente.post("/api/favoritos", json={
        "modalidade": "lotofacil",
        "nome": "meu 15",
        **jogo,
    })
    assert criar.status_code == 200
    dados = criar.json()
    assert dados["chave"]
    assert dados["jogo"]["dezenas"][0] == 1
    cid = dados["id"]
    de_novo = cliente.post("/api/favoritos", json={"modalidade": "lotofacil", **jogo})
    assert de_novo.json()["id"] == cid
    lista = cliente.get("/api/favoritos").json()
    assert len(lista) == 1
    assert lista[0]["modalidade_nome"] == "Lotofácil"
    apagar = cliente.delete(f"/api/favoritos/{cid}")
    assert apagar.status_code == 200
    assert cliente.get("/api/favoritos").json() == []
    falta = cliente.delete(f"/api/favoritos/{cid}")
    assert falta.status_code == 404


def test_mesmo_jogo_em_dois_carrinhos_vira_um_favorito():
    from caixa_apostas.application.commands import salvar_carrinho_command
    adapter = CarrinhosSqliteAdapter()
    modalidade = obter_modalidade("lotofacil")
    jogo = _jogo(1)
    salvar_carrinho_command(
        adapter, nome="Carrinho A", modalidade=modalidade, jogos=[jogo, _jogo(2)],
    )
    salvar_carrinho_command(
        adapter, nome="Carrinho B", modalidade=modalidade, jogos=[_jogo(1)],
    )
    fav = salvar_favorito_command(adapter, modalidade=modalidade, jogo=_jogo(1))
    assert chave_aposta(_jogo(1)) == fav.chave
    assert adapter.obter_favorito_por_chave("lotofacil", fav.chave).id == fav.id
    assert len(adapter.listar_favoritos("lotofacil")) == 1
    de_novo = salvar_favorito_command(adapter, modalidade=modalidade, jogo=_jogo(1))
    assert de_novo.id == fav.id
