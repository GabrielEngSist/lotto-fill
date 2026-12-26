"""Compat: a interface web mora em presentation.web / presentation.api."""

from caixa_apostas.presentation.api.app import app, main
from caixa_apostas.presentation.web.json_api import (
    api_completar_surpresinhas,
    api_conferir,
    api_csv,
    api_enviar,
    api_estimar,
    api_job,
    api_modalidades,
    api_parse_csv,
    api_resultado,
    api_simular,
    api_surpresinha,
    jogo_de_json,
    jogo_json,
    modalidade_json,
)

__all__ = [
    "api_completar_surpresinhas",
    "api_conferir",
    "api_csv",
    "api_enviar",
    "api_estimar",
    "api_job",
    "api_modalidades",
    "api_parse_csv",
    "api_resultado",
    "api_simular",
    "api_surpresinha",
    "app",
    "jogo_de_json",
    "jogo_json",
    "main",
    "modalidade_json",
]
