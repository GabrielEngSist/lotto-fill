from caixa_apostas.application.commands import salvar_carrinho_command
from caixa_apostas.domain.conferencia import ResultadoOficial
from caixa_apostas.domain.estatisticas import jogos_mais_provaveis, montar_estatisticas
from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.domain.modalidade import LOTOFACIL, obter_modalidade
from caixa_apostas.infrastructure.carrinhos_sqlite import CarrinhosSqliteAdapter
from caixa_apostas.infrastructure.resultados_sqlite import gravar, listar
from caixa_apostas.presentation.api.app import app
from fastapi.testclient import TestClient


def _resultado(numero: int, dezenas: list[int]) -> ResultadoOficial:
    return ResultadoOficial(encontrado=True, numero=numero, dezenas=dezenas)


def _jogo(*nums: int) -> Jogo:
    dezenas = list(nums)
    return Jogo(
        identificador="".join(f"{n:02d}" for n in dezenas),
        dezenas=dezenas,
        linha=1,
    )


def test_montar_estatisticas_frequencia_e_normal():
    resultados = [
        _resultado(1, list(range(1, 16))),
        _resultado(2, list(range(2, 17))),
        _resultado(3, list(range(3, 18))),
    ]
    jogos = [_jogo(*range(1, 16))]
    saida = montar_estatisticas(LOTOFACIL, resultados, jogos)
    assert saida["concursos"] == 3
    assert saida["jogador"]["confrontos"] == 3
    assert saida["jogador"]["media"] > 0
    vezes_1 = next(d["vezes"] for d in saida["dezenas"] if d["numero"] == 1)
    vezes_15 = next(d["vezes"] for d in saida["dezenas"] if d["numero"] == 15)
    assert vezes_15 >= vezes_1
    assert saida["normal"]["media"] > 0
    assert saida["sugeridos"]
    assert len(saida["sugeridos"][0]["dezenas"]) == 15


def test_jogos_mais_provaveis_usam_os_mais_frequentes():
    contagem = {n: 1 for n in range(1, 26)}
    for n in range(1, 16):
        contagem[n] = 10
    jogos = jogos_mais_provaveis(contagem, LOTOFACIL, quantidade=3)
    assert jogos[0].dezenas == list(range(1, 16))
    assert jogos[1].dezenas == list(range(2, 17))


def test_estatisticas_http_filtra_carrinho_de_outra_modalidade():
    gravar("lotofacil", _resultado(10, list(range(1, 16))))
    adapter = CarrinhosSqliteAdapter()
    salvar_carrinho_command(
        adapter,
        nome="Loto",
        modalidade=LOTOFACIL,
        jogos=[_jogo(*range(1, 16))],
    )
    salvar_carrinho_command(
        adapter,
        nome="Mega",
        modalidade=obter_modalidade("mega-sena"),
        jogos=[_jogo(1, 2, 3, 4, 5, 6)],
    )
    cliente = TestClient(app)
    res = cliente.get("/api/estatisticas", params={"modalidade": "lotofacil"})
    assert res.status_code == 200
    dados = res.json()
    assert dados["concursos"] == 1
    assert dados["jogador"]["jogos"] == 1
    assert listar("lotofacil")[0].numero == 10
    mega = cliente.get("/api/estatisticas", params={"modalidade": "mega-sena"})
    assert mega.json()["jogador"]["jogos"] == 1
    assert mega.json()["concursos"] == 0
