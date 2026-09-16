from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def _dados_temporarios(tmp_path, monkeypatch):
    """Cada teste usa um SQLite próprio em pasta temporária, nunca data/ do projeto."""
    monkeypatch.setenv("LOTTO_FILL_DATA", str(tmp_path))
    from caixa_apostas.infrastructure import caixa_api, carrinhos_sqlite, resultados_sqlite
    resultados_sqlite.resetar()
    carrinhos_sqlite.resetar()
    caixa_api._RESULTADO_CACHE.clear()
    yield
    caixa_api._RESULTADO_CACHE.clear()
    resultados_sqlite.resetar()
    carrinhos_sqlite.resetar()
