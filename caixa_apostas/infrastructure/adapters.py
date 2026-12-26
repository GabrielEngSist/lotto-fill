"""Adaptadores concretos das portas de saída."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from caixa_apostas.domain.jogo import Jogo, ResultadoLeitura
from caixa_apostas.domain.modalidade import Modalidade
from caixa_apostas.infrastructure.concurso_api import InfoConcurso, obter_info_concurso
from caixa_apostas.infrastructure.csv_jogos import escrever_csv, ler_csv_texto
from caixa_apostas.infrastructure.cookies_navegador import buscar_cookies_navegador


class ArquivoJogosAdapter:
    def ler_texto(
        self,
        texto: str,
        modalidade: Modalidade,
        origem: str = "planilha.csv",
    ) -> ResultadoLeitura:
        return ler_csv_texto(texto, modalidade, origem=origem)

    def escrever(
        self,
        caminho: str | Path,
        jogos: list[Jogo],
        modalidade: Modalidade,
    ) -> None:
        escrever_csv(caminho, jogos, modalidade)


class SessaoNavegadorAdapter:
    def cookies(self, navegador: str = "auto") -> list[dict[str, Any]]:
        try:
            sessao = buscar_cookies_navegador(navegador)
        except OSError:
            return []
        return sessao.cookies if sessao else []


class PreenchimentoPlaywrightAdapter:
    def preencher(
        self,
        modalidade: Modalidade,
        jogos: list[Jogo],
        *,
        cookies: list[dict[str, Any]],
        teimosinha: int,
        favorito: str,
        salvar_favorito: bool,
        log: Callable[[str], None],
        screenshots: Path,
    ) -> Any:
        from caixa_apostas.infrastructure.playwright_caixa import CaixaBrowser

        with CaixaBrowser(
            cookies=cookies,
            modalidade=modalidade,
            teimosinha=teimosinha,
            screenshots=screenshots,
            log=log,
            manter_aberto=True,
            esperar_login_na_pagina=True,
        ) as caixa:
            caixa.aguardar_login_manual()
            caixa.abrir_modalidade()
            relatorio = caixa.preencher_jogos(jogos)
            if relatorio.ok and salvar_favorito:
                caixa.salvar_carrinho_favorito(favorito)
        return relatorio


class InfoConcursoAdapter:
    def obter(self, modalidade: Modalidade, timeout: float = 8.0) -> InfoConcurso | None:
        return obter_info_concurso(modalidade, timeout)
