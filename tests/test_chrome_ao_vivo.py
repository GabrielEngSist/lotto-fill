from caixa_apostas.domain.modalidade import obter_modalidade
from caixa_apostas.infrastructure.chrome_ao_vivo import (
    PaginaChrome,
    _envolver_evaluate,
    _parse_resultado,
)
from caixa_apostas.infrastructure.playwright_caixa import CaixaBrowser


def test_envolver_evaluate_sem_argumento():
    js = _envolver_evaluate("() => 1+1", None, False)
    assert "__fn()" in js
    assert "JSON.stringify" in js


def test_envolver_evaluate_com_numero():
    js = _envolver_evaluate("(n) => n", 7, True)
    assert "__fn(__arg)" in js
    assert "7" in js


def test_parse_resultado_json():
    assert _parse_resultado("true") is True
    assert _parse_resultado('{"ok":1}') == {"ok": 1}
    assert _parse_resultado("") is None


def test_pagina_chrome_evaluate_usa_executor():
    visto = {}

    def executar(janela, aba, js):
        visto["janela"] = janela
        visto["aba"] = aba
        visto["js"] = js
        return "true"

    pagina = PaginaChrome(2, 3, executar=executar)
    pagina._sincronizar_aba = lambda: None  # type: ignore[method-assign]
    assert pagina.evaluate("() => true") is True
    assert visto["janela"] == 2
    assert visto["aba"] == 3
    assert "__fn()" in visto["js"]


def test_envio_sem_cookie_usa_chrome_ao_vivo(monkeypatch):
    chamadas = {"n": 0}

    class _Pagina:
        def set_default_timeout(self, _ms):
            return None

        def goto(self, *_a, **_k):
            return None

        def wait_for_timeout(self, _ms):
            return None

        def evaluate(self, *_a, **_k):
            return None

        def bring_to_front(self):
            return None

    def conectar(_url, timeout_ms=0):
        chamadas["n"] += 1
        return _Pagina()

    monkeypatch.setattr(
        "caixa_apostas.infrastructure.chrome_ao_vivo.chrome_instalado",
        lambda: True,
    )
    monkeypatch.setattr(
        "caixa_apostas.infrastructure.chrome_ao_vivo.conectar_pagina_caixa",
        conectar,
    )

    caixa = CaixaBrowser(
        cookies=[],
        modalidade=obter_modalidade("mega-sena"),
        log=lambda _msg: None,
    )
    caixa._dispensar_dialogs = lambda: None  # type: ignore[method-assign]
    caixa.trazer_para_frente = lambda: None  # type: ignore[method-assign]
    assert caixa._abrir_chrome_ao_vivo() is True
    assert chamadas["n"] == 1
    assert caixa._chrome_ao_vivo is True
