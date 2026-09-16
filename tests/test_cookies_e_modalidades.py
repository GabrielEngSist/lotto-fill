from caixa_apostas.infrastructure.cookies import (
    carregar_cookies,
    parse_cookie_header,
    parse_json_cookies,
    parse_netscape,
)
from caixa_apostas.domain.modalidade import (
    concurso_atual_da_serie,
    especial_de,
    modalidade_para_concurso,
    obter_modalidade,
)


def test_aliases_modalidade():
    assert obter_modalidade("Mega Sena").chave == "mega-sena"
    assert obter_modalidade("loto-facil").chave == "lotofacil"
    assert obter_modalidade("virada").chave == "mega-da-virada"
    assert obter_modalidade("+Milionária").chave == "mais-milionaria"
    assert obter_modalidade(
        "lotofacil/especial").chave == "lotofacil-independencia"
    assert obter_modalidade(
        "lotofacil-independencia").hash_path == "lotofacil/especial"


def test_especial_da_mesma_familia():
    assert especial_de(obter_modalidade("lotofacil")
                       ).chave == "lotofacil-independencia"
    assert especial_de(obter_modalidade("mega-sena")).chave == "mega-da-virada"
    assert especial_de(obter_modalidade("quina")).chave == "quina-sao-joao"
    assert especial_de(obter_modalidade("lotofacil-independencia")) is None
    assert especial_de(obter_modalidade("lotomania")) is None


def test_concurso_atual_e_especiais():
    assert concurso_atual_da_serie(3779) == 3780
    assert concurso_atual_da_serie(3779, 3780) == 3780
    loto = obter_modalidade("lotofacil")
    assert modalidade_para_concurso(
        loto, 3780,
        data_ultimo="03/09/2026",
        data_proximo="15/09/2026",
    ).chave == "lotofacil-independencia"
    assert modalidade_para_concurso(
        loto, 3771,
        data_ultimo="24/08/2026",
        data_proximo="25/08/2026",
    ).chave == "lotofacil"
    mega = obter_modalidade("mega-sena")
    assert modalidade_para_concurso(
        mega, 2800,
        data_ultimo="28/12/2026",
        data_proximo="31/12/2026",
    ).chave == "mega-da-virada"
    assert modalidade_para_concurso(
        obter_modalidade("lotofacil-independencia"),
        1,
        data_ultimo="01/01/2026",
        data_proximo="02/01/2026",
    ).chave == "lotofacil-independencia"


def test_parse_cookie_header():
    cookies = parse_cookie_header("Cookie: JSESSIONID=abc123; outro=xyz")
    nomes = {c["name"]: c["value"] for c in cookies}
    assert nomes["JSESSIONID"] == "abc123"
    assert nomes["outro"] == "xyz"


def test_parse_netscape(tmp_path):
    texto = (
        "# Netscape HTTP Cookie File\n"
        ".loteriasonline.caixa.gov.br\tTRUE\t/\tTRUE\t0\tJSESSIONID\tabc\n"
    )
    cookies = parse_netscape(texto)
    assert cookies[0]["name"] == "JSESSIONID"
    assert cookies[0]["value"] == "abc"


def test_parse_json():
    cookies = parse_json_cookies(
        '[{"name": "JSESSIONID", "value": "zzz", "domain": ".loteriasonline.caixa.gov.br"}]'
    )
    assert cookies[0]["value"] == "zzz"


def test_carregar_de_arquivo(tmp_path):
    arquivo = tmp_path / "cookies.txt"
    arquivo.write_text("JSESSIONID=token; PATH=/silce-web", encoding="utf-8")
    cookies = carregar_cookies(arquivo=arquivo)
    assert any(c["name"] == "JSESSIONID" and c["value"]
               == "token" for c in cookies)
    assert all(c["name"].lower() != "path" for c in cookies)
