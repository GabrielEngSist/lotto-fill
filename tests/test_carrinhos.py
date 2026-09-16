from caixa_apostas.application.commands import (
    marcar_concurso_envio_command,
    salvar_carrinho_command,
)
from caixa_apostas.application.queries import identificar_concurso_aberto
from caixa_apostas.domain.carrinho import CarrinhoSalvo
from caixa_apostas.domain.conferencia import ResultadoOficial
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


class FakeResultados:
    def __init__(self, ultimo, proximo=None, locais=None):
        self.ultimo = ultimo
        self.proximo = proximo
        self.locais = locais or []
        self.buscas = []

    def buscar(self, modalidade, numero=None, timeout=12.0):
        self.buscas.append(numero)
        if self.ultimo is None:
            return ResultadoOficial(False)
        return ResultadoOficial(
            True, numero=self.ultimo, proximo=self.proximo)

    def listar_locais(self, modalidade):
        return self.locais

    def historico(self, *a, **k):
        return {}


def test_sqlite_salvar_listar_excluir(tmp_path):
    adapter = CarrinhosSqliteAdapter()
    salvo = adapter.salvar(CarrinhoSalvo(
        nome="Família",
        modalidade="lotofacil",
        jogos=[_jogo(1), _jogo(2)],
        teimosinha=2,
        cotas=4,
        origem="manual",
        concurso=3780,
        ultimo_sorteado=3779,
    )
    )
    assert salvo.id is not None
    assert len(salvo.jogos) == 2
    assert salvo.concurso == 3780
    assert salvo.ultimo_sorteado == 3779
    lista = adapter.listar("lotofacil")
    assert len(lista) == 1
    assert lista[0].nome == "Família"
    assert lista[0].teimosinha == 2
    assert lista[0].cotas == 4
    assert lista[0].jogos[0].dezenas[0] == 1
    assert adapter.excluir(salvo.id) is True
    assert adapter.listar() == []


def test_sqlite_atualizar_jogos_preserva_concurso(tmp_path):
    adapter = CarrinhosSqliteAdapter()
    salvo = adapter.salvar(CarrinhoSalvo(
        nome="Família",
        modalidade="lotofacil",
        jogos=[_jogo(1)],
        concurso=101,
        ultimo_sorteado=100,
    ))
    salvo.nome = "Família 2"
    salvo.jogos = [_jogo(1), _jogo(2)]
    atualizado = adapter.atualizar(salvo)
    assert atualizado.nome == "Família 2"
    assert len(atualizado.jogos) == 2
    assert atualizado.concurso == 101
    assert atualizado.ultimo_sorteado == 100


def test_identificar_concurso_ultimo_mais_um():
    fake = FakeResultados(100)
    info = identificar_concurso_aberto(fake, obter_modalidade("lotofacil"))
    assert info["ok"] is True
    assert info["ultimo_sorteado"] == 100
    assert info["concurso"] == 101
    assert fake.buscas == [None]


def test_identificar_concurso_fallback_local():
    fake = FakeResultados(
        None,
        locais=[ResultadoOficial(True, numero=50)],
    )
    info = identificar_concurso_aberto(fake, obter_modalidade("lotofacil"))
    assert info["concurso"] == 51
    assert info["ultimo_sorteado"] == 50


def test_salvar_carimba_concurso_na_criacao(tmp_path):
    adapter = CarrinhosSqliteAdapter()
    fake = FakeResultados(3779)
    salvo = salvar_carrinho_command(
        adapter,
        nome="Indep",
        modalidade=obter_modalidade("lotofacil"),
        jogos=[_jogo(1), _jogo(2)],
        resultados=fake,
    )
    assert salvo.concurso == 3780
    assert salvo.ultimo_sorteado == 3779
    outro = salvar_carrinho_command(
        adapter,
        nome="Indep",
        modalidade=obter_modalidade("lotofacil"),
        jogos=[_jogo(1), _jogo(2), _jogo(3)],
        carrinho_id=salvo.id,
        resultados=FakeResultados(3780),
    )
    assert outro.id == salvo.id
    assert len(outro.jogos) == 3
    assert outro.concurso == 3780


def test_atualizar_preenche_concurso_se_faltava(tmp_path):
    adapter = CarrinhosSqliteAdapter()
    salvo = adapter.salvar(CarrinhoSalvo(
        nome="Antigo",
        modalidade="lotofacil",
        jogos=[_jogo(1)],
    ))
    assert salvo.concurso is None
    atualizado = salvar_carrinho_command(
        adapter,
        nome="Antigo",
        modalidade=obter_modalidade("lotofacil"),
        jogos=[_jogo(1), _jogo(2)],
        carrinho_id=salvo.id,
        resultados=FakeResultados(90),
    )
    assert atualizado.concurso == 91
    assert atualizado.ultimo_sorteado == 90
    assert len(atualizado.jogos) == 2


def test_marcar_envio_busca_ultimo_de_novo(tmp_path):
    adapter = CarrinhosSqliteAdapter()
    salvo = salvar_carrinho_command(
        adapter,
        nome="Indep",
        modalidade=obter_modalidade("lotofacil"),
        jogos=[_jogo(1)],
        resultados=FakeResultados(100),
    )
    assert salvo.concurso == 101
    atualizado, info = marcar_concurso_envio_command(
        adapter,
        FakeResultados(101),
        salvo.id,
        obter_modalidade("lotofacil"),
    )
    assert info["concurso"] == 102
    assert atualizado.concurso == 101
    assert atualizado.concurso_enviado == 102
    assert atualizado.enviado_em


def test_carrinhos_http(tmp_path, monkeypatch):
    fake = FakeResultados(200)
    monkeypatch.setattr("caixa_apostas.composition.resultados", fake)
    cliente = TestClient(app)
    vazio = cliente.post("/api/carrinhos", json={
        "modalidade": "lotofacil",
        "nome": "Vazio",
        "jogos": [],
    })
    assert vazio.status_code == 400
    jogo = {
        "identificador": "010203040506070809101112131415",
        "dezenas": list(range(1, 16)),
        "extras": {},
    }
    criar = cliente.post("/api/carrinhos", json={
        "modalidade": "lotofacil",
        "nome": "Independência",
        "teimosinha": 1,
        "cotas": 2,
        "origem": "import",
        "jogos": [jogo],
    })
    assert criar.status_code == 200
    dados = criar.json()
    assert dados["nome"] == "Independência"
    assert dados["origem"] == "import"
    assert len(dados["jogos"]) == 1
    assert dados["concurso"] == 201
    assert dados["ultimo_sorteado"] == 200
    cid = dados["id"]
    aberto = cliente.get("/api/concurso-atual", params={"modalidade": "lotofacil"})
    assert aberto.json()["concurso"] == 201
    obtido = cliente.get(f"/api/carrinhos/{cid}").json()
    assert len(obtido["jogos"]) == 1
    outro = {
        "identificador": "020203040506070809101112131415",
        "dezenas": [2] + list(range(2, 16)),
        "extras": {},
    }
    atualizar = cliente.post("/api/carrinhos", json={
        "id": cid,
        "modalidade": "lotofacil",
        "nome": "Independência",
        "jogos": [jogo, outro],
    })
    assert atualizar.status_code == 200
    assert len(atualizar.json()["jogos"]) == 2
    assert atualizar.json()["concurso"] == 201
    lista = cliente.get("/api/carrinhos").json()
    assert len(lista) == 1
    assert lista[0]["modalidade_nome"] == "Lotofácil"
    apagar = cliente.delete(f"/api/carrinhos/{cid}")
    assert apagar.status_code == 200
    assert cliente.get("/api/carrinhos").json() == []
    falta = cliente.delete(f"/api/carrinhos/{cid}")
    assert falta.status_code == 404
    falta_get = cliente.get(f"/api/carrinhos/{cid}")
    assert falta_get.status_code == 404
