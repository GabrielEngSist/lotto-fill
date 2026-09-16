"""Composition root: liga portas aos adaptadores."""

from __future__ import annotations

from pathlib import Path

from caixa_apostas.infrastructure.adapters import (
    ArquivoJogosAdapter,
    InfoConcursoAdapter,
    PreenchimentoPlaywrightAdapter,
    SessaoNavegadorAdapter,
)
from caixa_apostas.infrastructure.caixa_api import CaixaResultadoAdapter
from caixa_apostas.infrastructure.carrinhos_sqlite import CarrinhosSqliteAdapter
from caixa_apostas.infrastructure.jobs import JobFilaMemoria

RAIZ = Path(__file__).resolve().parent.parent

resultados = CaixaResultadoAdapter()
arquivos = ArquivoJogosAdapter()
sessao = SessaoNavegadorAdapter()
preenchimento = PreenchimentoPlaywrightAdapter()
info_concurso = InfoConcursoAdapter()
jobs = JobFilaMemoria()
carrinhos = CarrinhosSqliteAdapter()
favoritos = carrinhos
