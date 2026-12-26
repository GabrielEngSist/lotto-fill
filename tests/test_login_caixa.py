from caixa_apostas.domain.modalidade import obter_modalidade
from caixa_apostas.infrastructure.playwright_caixa import JS_LOGADO, CaixaBrowser


class _PaginaFalsa:
    def wait_for_timeout(self, _ms: int) -> None:
        return None


def _caixa(*, esperar_pagina: bool) -> CaixaBrowser:
    caixa = CaixaBrowser(
        cookies=[],
        modalidade=obter_modalidade("mega-sena"),
        esperar_login_na_pagina=esperar_pagina,
        log=lambda _msg: None,
    )
    caixa.page = _PaginaFalsa()
    caixa._dispensar_dialogs = lambda: None  # type: ignore[method-assign]
    return caixa


def test_envio_web_espera_login_na_pagina_mesmo_com_terminal():
    caixa = _caixa(esperar_pagina=True)
    assert caixa._deve_esperar_login_na_pagina(None) is True


def test_js_logado_reconhece_minha_conta_mesmo_com_sair_no_menu_fechado():
    assert "suaconta" in JS_LOGADO
    assert "data-sua-conta-logado" in JS_LOGADO
    assert "minha conta" in JS_LOGADO
    assert 'getElementById("sair")' in JS_LOGADO


def test_login_web_continua_quando_a_sessao_aparece():
    caixa = _caixa(esperar_pagina=True)
    vistos = {"n": 0}

    def parece() -> bool:
        vistos["n"] += 1
        return vistos["n"] >= 3

    caixa.parece_logado = parece  # type: ignore[method-assign]
    caixa.aguardar_login_manual()
    assert vistos["n"] >= 3
