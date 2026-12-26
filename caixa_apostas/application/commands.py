"""Commands: alterar estado (gerar CSV, enfileirar envio à Caixa)."""

from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Callable

from datetime import datetime, timezone

from caixa_apostas.application.ports import (
    ArquivoJogosPort,
    CarrinhosPort,
    FavoritosPort,
    JobFilaPort,
    PreenchimentoPort,
    ResultadoLoteriaPort,
    SessaoNavegadorPort,
)
from caixa_apostas.domain.carrinho import ORIGENS, CarrinhoSalvo
from caixa_apostas.domain.favorito import ApostaFavorita, chave_aposta, nome_favorito_padrao
from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.domain.modalidade import Modalidade

_ENVIO_LOCK = threading.Lock()


def salvar_carrinho_command(
    carrinhos: CarrinhosPort,
    *,
    nome: str,
    modalidade: Modalidade,
    jogos: list[Jogo],
    teimosinha: int = 0,
    cotas: int = 1,
    origem: str = "manual",
    carrinho_id: int | None = None,
    resultados: ResultadoLoteriaPort | None = None,
) -> CarrinhoSalvo:
    if not jogos:
        raise ValueError("o carrinho está vazio")
    titulo = str(nome or "").strip() or modalidade.nome
    origem_ok = origem if origem in ORIGENS else "manual"
    if carrinho_id:
        atual = carrinhos.obter(int(carrinho_id))
        if atual is None:
            raise KeyError("carrinho não encontrado")
        atual.nome = titulo
        atual.jogos = list(jogos)
        atual.teimosinha = max(0, int(teimosinha or 0))
        atual.cotas = max(1, int(cotas or 1))
        atual.origem = origem_ok
        if atual.concurso is None and resultados is not None:
            from caixa_apostas.application.queries import identificar_concurso_aberto
            info = identificar_concurso_aberto(resultados, modalidade)
            atual.concurso = info.get("concurso")
            if atual.ultimo_sorteado is None:
                atual.ultimo_sorteado = info.get("ultimo_sorteado")
        return carrinhos.atualizar(atual)
    from caixa_apostas.application.queries import identificar_concurso_aberto
    info = (
        identificar_concurso_aberto(resultados, modalidade)
        if resultados is not None
        else {"concurso": None, "ultimo_sorteado": None}
    )
    return carrinhos.salvar(CarrinhoSalvo(
        nome=titulo,
        modalidade=modalidade.chave,
        jogos=list(jogos),
        teimosinha=max(0, int(teimosinha or 0)),
        cotas=max(1, int(cotas or 1)),
        origem=origem_ok,
        concurso=info.get("concurso"),
        ultimo_sorteado=info.get("ultimo_sorteado"),
    ))


def marcar_concurso_envio_command(
    carrinhos: CarrinhosPort,
    resultados: ResultadoLoteriaPort,
    carrinho_id: int,
    modalidade: Modalidade,
) -> tuple[CarrinhoSalvo, dict[str, Any]]:
    from caixa_apostas.application.queries import identificar_concurso_aberto
    item = carrinhos.obter(int(carrinho_id))
    if item is None:
        raise KeyError("carrinho não encontrado")
    info = identificar_concurso_aberto(resultados, modalidade)
    if info.get("concurso"):
        item.concurso_enviado = int(info["concurso"])
    if info.get("ultimo_sorteado") and item.ultimo_sorteado is None:
        item.ultimo_sorteado = int(info["ultimo_sorteado"])
    item.enviado_em = datetime.now(timezone.utc).isoformat()
    return carrinhos.atualizar(item), info


def excluir_carrinho_command(carrinhos: CarrinhosPort, carrinho_id: int) -> None:
    if not carrinhos.excluir(int(carrinho_id)):
        raise KeyError("carrinho não encontrado")


def salvar_favorito_command(
    favoritos: FavoritosPort,
    *,
    modalidade: Modalidade,
    jogo: Jogo,
    nome: str = "",
) -> ApostaFavorita:
    if not jogo.dezenas and not jogo.identificador:
        raise ValueError("informe as dezenas da aposta")
    chave = chave_aposta(jogo)
    existente = favoritos.obter_favorito_por_chave(modalidade.chave, chave)
    if existente is not None:
        return existente
    return favoritos.salvar_favorito(ApostaFavorita(
        modalidade=modalidade.chave,
        jogo=jogo,
        chave=chave,
        nome=str(nome or "").strip(),
    ))


def excluir_favorito_command(favoritos: FavoritosPort, favorito_id: int) -> None:
    if not favoritos.excluir_favorito(int(favorito_id)):
        raise KeyError("aposta favorita não encontrada")


def atualizar_resultados_command(
    resultados: ResultadoLoteriaPort,
    modalidade: Modalidade,
    quantidade: int = 200,
    timeout: float = 12.0,
) -> dict[str, Any]:
    atuais = resultados.listar_locais(modalidade)
    ja = {int(r.numero) for r in atuais if r.numero}
    ultimo = resultados.buscar(modalidade, None, timeout)
    if not ultimo.encontrado or not ultimo.numero:
        raise ValueError(
            "não achei o último concurso desta modalidade na Caixa")
    topo = int(ultimo.numero)
    ja.add(topo)
    pedido = int(quantidade or 0)
    if pedido > 0:
        inicio = max(1, topo - pedido + 1)
    else:
        inicio = 1
    pendentes = [
        numero
        for numero in range(topo, inicio - 1, -1)
        if numero >= 1 and numero not in ja
    ]
    buscados = 0
    faltando: list[int] = []
    total = len(pendentes)
    paralelo = total <= 80
    tamanho = 8 if paralelo else 1
    trabalhadores = 2 if paralelo else 1
    pausa = 0.8 if paralelo else 0.25
    falhas_seguidas = 0
    for i in range(0, total, tamanho):
        lote = pendentes[i:i + tamanho]
        falhas_lote = 0
        with ThreadPoolExecutor(max_workers=trabalhadores) as pool:
            futuros = {
                pool.submit(resultados.buscar, modalidade, numero, timeout): numero
                for numero in lote
            }
            for futuro in as_completed(futuros):
                numero = futuros[futuro]
                buscados += 1
                try:
                    item = futuro.result()
                except Exception:
                    faltando.append(numero)
                    falhas_lote += 1
                    continue
                if item.encontrado and item.numero:
                    ja.add(int(item.numero))
                else:
                    faltando.append(numero)
                    falhas_lote += 1
        if falhas_lote:
            falhas_seguidas += falhas_lote
        else:
            falhas_seguidas = 0
        if total >= 40 and (buscados % 20 == 0 or buscados == total):
            print(
                f"{modalidade.api_slug} {buscados}/{total} baixados, "
                f"{len(ja)} no banco, {len(faltando)} falhas",
                flush=True,
            )
        if i + tamanho >= total:
            break
        if falhas_seguidas >= 3:
            time.sleep(min(30.0, 2.0 * falhas_seguidas))
        elif total >= 40:
            time.sleep(pausa)
    if faltando:
        ainda = []
        for numero in list(faltando):
            try:
                item = resultados.buscar(modalidade, numero, timeout)
            except Exception:
                ainda.append(numero)
                time.sleep(1.5)
                continue
            if item.encontrado and item.numero:
                ja.add(int(item.numero))
            else:
                ainda.append(numero)
                time.sleep(1.5)
            if total >= 40:
                time.sleep(0.5)
        faltando = ainda
    locais = resultados.listar_locais(modalidade)
    return {
        "ok": True,
        "pedidos": pedido or (topo - inicio + 1),
        "pendentes": len(pendentes),
        "novos": buscados,
        "usados": len(locais),
        "faltando": faltando,
        "ultimo": topo,
        "primeiro": min((int(r.numero) for r in locais if r.numero), default=topo),
    }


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
    if not _ENVIO_LOCK.acquire(blocking=False):
        log("Já existe um envio em andamento no Chrome. Aguardando terminar…")
        _ENVIO_LOCK.acquire()
    try:
        saida = raiz / "planilhas" / \
            f"apostas_{modalidade.chave}_{len(jogos)}jogos.csv"
        arquivos.escrever(saida, jogos, modalidade)
        log(f"Planilha gravada em {saida}")
        cookies = sessao.cookies("auto")
        if cookies:
            log(f"Sessão do navegador: {len(cookies)} cookie(s).")
        else:
            log(
                "Não li os cookies do navegador. "
                "Vou usar a sessão que já está logada no Chrome."
            )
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
    finally:
        _ENVIO_LOCK.release()
