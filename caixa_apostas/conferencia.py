"""Compat: conferência de domínio + busca na API da Caixa."""

from caixa_apostas.domain.conferencia import (
    FaixaRateio,
    ResultadoOficial,
    aplicar_cotas,
    aplicar_premio_atual,
    conferir_jogos,
    dezenas_do_sorteio,
    estimar_volante,
    faixa_json,
    media_das_faixas,
    parse_reais,
    rateio_de_json,
    resultado_json,
)
from caixa_apostas.infrastructure.caixa_api import buscar_historico, buscar_resultado

__all__ = [
    "FaixaRateio",
    "ResultadoOficial",
    "aplicar_cotas",
    "aplicar_premio_atual",
    "buscar_historico",
    "buscar_resultado",
    "conferir_jogos",
    "dezenas_do_sorteio",
    "estimar_volante",
    "faixa_json",
    "media_das_faixas",
    "parse_reais",
    "rateio_de_json",
    "resultado_json",
]
