"""Commands: alterar estado (gerar CSV, enfileirar envio à Caixa)."""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Any, Callable

from caixa_apostas.application.ports import (
    ArquivoJogosPort,
    JobFilaPort,
    PreenchimentoPort,
    SessaoNavegadorPort,
)
from caixa_apostas.domain.favorito import nome_favorito_padrao
from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.domain.modalidade import Modalidade


def exportar_csv_command(
    arquivos: ArquivoJogosPort,
    destino: Path,
    modalidade: Modalidade,
    jogos: list[Jogo],
) -> tuple[bytes, str]:
    if not jogos:
        raise ValueError("o carrinho está vazio")
    arquivos.escrever(destino, jogos, modalidade)
    return destino.read_bytes(), destino.name


def enviar_apostas_command(
    *,
    jobs: JobFilaPort,
    arquivos: ArquivoJogosPort,
    sessao: SessaoNavegadorPort,
    preenchimento: PreenchimentoPort,
    raiz: Path,
    modalidade: Modalidade,
    jogos: list[Jogo],
    teimosinha: int,
    nome: str,
    salvar_favorito: bool,
) -> str:
    if not jogos:
        raise ValueError("o carrinho está vazio")
    job_id = jobs.criar()
    threading.Thread(
        target=_executar_envio,
        args=(
            job_id, jobs, arquivos, sessao, preenchimento, raiz,
            modalidade, jogos, teimosinha, nome, salvar_favorito,
        ),
        daemon=True,
    ).start()
    return job_id


def consultar_job_query(jobs: JobFilaPort, job_id: str) -> dict[str, Any]:
    job = jobs.obter(job_id)
    if not job:
        raise KeyError("envio não encontrado")
    return {"ok": True, **job}


def _executar_envio(
    job_id: str,
    jobs: JobFilaPort,
    arquivos: ArquivoJogosPort,
    sessao: SessaoNavegadorPort,
    preenchimento: PreenchimentoPort,
    raiz: Path,
    modalidade: Modalidade,
    jogos: list[Jogo],
    teimosinha: int,
    nome: str,
    salvar_favorito: bool,
) -> None:
    log: Callable[[str], None] = lambda msg: jobs.log(job_id, msg)
    try:
        saida = raiz / "planilhas" / \
            f"apostas_{modalidade.chave}_{len(jogos)}jogos.csv"
        arquivos.escrever(saida, jogos, modalidade)
        log(f"Planilha gravada em {saida}")
        cookies = sessao.cookies("auto")
        favorito = nome_favorito_padrao(saida, nome or None)
        relatorio = preenchimento.preencher(
            modalidade,
            jogos,
            cookies=cookies,
            teimosinha=teimosinha,
            favorito=favorito,
            salvar_favorito=salvar_favorito,
            log=log,
            screenshots=raiz / "screenshots",
        )
        jobs.concluir(job_id, ok=len(relatorio.ok),
                      falhas=len(relatorio.falhas))
        log("Pronto. Confira o carrinho no navegador da Caixa antes de pagar.")
    except Exception as exc:
        jobs.concluir(job_id, erro=str(exc))
        log(f"Erro: {exc}")
