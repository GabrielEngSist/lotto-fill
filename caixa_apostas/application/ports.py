"""Portas de saída: a aplicação não conhece HTTP da Caixa nem Playwright."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Protocol

from caixa_apostas.domain.carrinho import CarrinhoSalvo
from caixa_apostas.domain.conferencia import ResultadoOficial
from caixa_apostas.domain.favorito import ApostaFavorita
from caixa_apostas.domain.jogo import Jogo, ResultadoLeitura
from caixa_apostas.domain.modalidade import Modalidade


class ResultadoLoteriaPort(Protocol):
    def buscar(
        self,
        modalidade: Modalidade,
        numero: int | None = None,
        timeout: float = 12.0,
    ) -> ResultadoOficial:
        ...

    def historico(
        self,
        modalidade: Modalidade,
        quantidade: int,
        ultimo: int | None = None,
        timeout: float = 12.0,
        cache: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        ...

    def listar_locais(self, modalidade: Modalidade) -> list[ResultadoOficial]:
        ...


class InfoConcursoPort(Protocol):
    def obter(self, modalidade: Modalidade, timeout: float = 8.0) -> Any:
        ...


class ArquivoJogosPort(Protocol):
    def ler_texto(
        self,
        texto: str,
        modalidade: Modalidade,
        origem: str = "planilha.csv",
    ) -> ResultadoLeitura:
        ...

    def escrever(
        self,
        caminho: str | Path,
        jogos: list[Jogo],
        modalidade: Modalidade,
    ) -> None:
        ...


class SessaoNavegadorPort(Protocol):
    def cookies(self, navegador: str = "auto") -> list[dict[str, Any]]:
        ...


class PreenchimentoPort(Protocol):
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
        ...


class CarrinhosPort(Protocol):
    def salvar(self, carrinho: CarrinhoSalvo) -> CarrinhoSalvo:
        ...

    def atualizar(self, carrinho: CarrinhoSalvo) -> CarrinhoSalvo:
        ...

    def listar(self, modalidade: str | None = None) -> list[CarrinhoSalvo]:
        ...

    def obter(self, carrinho_id: int) -> CarrinhoSalvo | None:
        ...

    def excluir(self, carrinho_id: int) -> bool:
        ...


class FavoritosPort(Protocol):
    def salvar_favorito(self, item: ApostaFavorita) -> ApostaFavorita:
        ...

    def listar_favoritos(self, modalidade: str | None = None) -> list[ApostaFavorita]:
        ...

    def obter_favorito_por_chave(
        self, modalidade: str, chave: str
    ) -> ApostaFavorita | None:
        ...

    def excluir_favorito(self, favorito_id: int) -> bool:
        ...


class JobFilaPort(Protocol):
    def criar(self) -> str:
        ...

    def obter(self, job_id: str) -> dict[str, Any] | None:
        ...

    def log(self, job_id: str, msg: str) -> None:
        ...

    def concluir(
        self,
        job_id: str,
        *,
        ok: int = 0,
        falhas: int = 0,
        erro: str | None = None,
    ) -> None:
        ...
