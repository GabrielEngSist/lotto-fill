"""Geração de volantes aleatórios, sem repetir jogos já existentes."""

from __future__ import annotations

import random
from dataclasses import dataclass

from caixa_apostas.domain.jogo import Jogo, chave_aposta
from caixa_apostas.domain.modalidade import Modalidade
from caixa_apostas.domain.simulacao import (
    custo_com_teimosinha,
    preco_volante,
)


@dataclass(frozen=True)
class Configuracao:
    dezenas: int
    quantidade: int


class GeradorError(ValueError):
    pass


def pode_gerar(modalidade: Modalidade) -> bool:
    return modalidade.extra not in {"colunas", "loteca"}


def chave_jogo(jogo: Jogo, modalidade: Modalidade) -> tuple[int, ...]:
    if modalidade.extra == "colunas":
        return tuple(jogo.dezenas)
    return tuple(sorted(jogo.dezenas))


def parse_configs(valores: list[str] | tuple[str, ...]) -> list[Configuracao]:
    configs: list[Configuracao] = []
    for item in valores:
        if isinstance(item, (list, tuple)):
            configs.extend(parse_configs(list(item)))
            continue
        for parte in str(item).replace(",", " ").split():
            if parte:
                configs.append(parse_config(parte))
    return configs


def parse_config(texto: str) -> Configuracao:
    bruto = texto.strip().lower().replace("x", ":").replace("-", ":")
    if ":" not in bruto:
        raise GeradorError(
            f"configuração inválida: {texto!r} (use dezenas:quantidade)")
    esq, dir_ = bruto.split(":", 1)
    try:
        dezenas = int(esq)
        quantidade = int(dir_)
    except ValueError as exc:
        raise GeradorError(f"configuração inválida: {texto!r}") from exc
    if dezenas <= 0 or quantidade <= 0:
        raise GeradorError(f"configuração inválida: {texto!r}")
    return Configuracao(dezenas, quantidade)


def validar_configuracao(config: Configuracao, modalidade: Modalidade) -> None:
    if not pode_gerar(modalidade):
        raise GeradorError(
            f"{modalidade.nome} não tem gerador aleatório nesta versão."
        )
    if not modalidade.min_dezenas <= config.dezenas <= modalidade.max_dezenas:
        raise GeradorError(
            f"{modalidade.nome} aceita {modalidade.min_dezenas}–"
            f"{modalidade.max_dezenas} dezenas, veio {config.dezenas}"
        )


def _extras_aleatorios(modalidade: Modalidade, rng: random.Random) -> dict[str, object]:
    if modalidade.extra == "mes":
        return {"mes": rng.randint(1, 12)}
    if modalidade.extra == "time":
        return {"time": rng.randint(1, 80)}
    if modalidade.extra == "trevos":
        return {"trevos": sorted(rng.sample(range(1, 7), 2))}
    return {}


def gerar_um(
    modalidade: Modalidade,
    qtd_dezenas: int,
    vistos: set[tuple[int, ...]],
    rng: random.Random | None = None,
    *,
    linha: int = 0,
) -> Jogo:
    rng = rng or random.Random()
    validar_configuracao(Configuracao(qtd_dezenas, 1), modalidade)
    universo = list(range(modalidade.dezena_min, modalidade.dezena_max + 1))
    for _ in range(20_000):
        dezenas = sorted(rng.sample(universo, qtd_dezenas))
        chave = tuple(dezenas)
        if chave in vistos:
            continue
        vistos.add(chave)
        ident = "".join(f"{n:0{modalidade.largura_digitos}d}" for n in dezenas)
        return Jogo(
            identificador=ident,
            dezenas=dezenas,
            linha=linha,
            extras=_extras_aleatorios(modalidade, rng),
            numeros_brutos=ident,
        )
    raise GeradorError(
        "não consegui gerar um jogo inédito; o espaço de combinações esgotou")


def aplicar_configs_ao_restante(
    configs: list[Configuracao],
    restante: int,
    *,
    dezenas_padrao: int | None = None,
) -> list[Configuracao]:
    if restante <= 0:
        return []
    saida: list[Configuracao] = []
    falta = restante
    for config in configs:
        if falta <= 0:
            break
        qtd = min(config.quantidade, falta)
        saida.append(Configuracao(config.dezenas, qtd))
        falta -= qtd
    if falta > 0 and dezenas_padrao is not None:
        saida.append(Configuracao(dezenas_padrao, falta))
    return saida


def gerar_jogos(
    modalidade: Modalidade,
    configs: list[Configuracao],
    *,
    vistos: set[tuple[int, ...]] | None = None,
    rng: random.Random | None = None,
    linha_inicio: int = 1000,
) -> list[Jogo]:
    rng = rng or random.Random()
    usados = set(vistos or ())
    jogos: list[Jogo] = []
    linha = linha_inicio
    for config in configs:
        validar_configuracao(config, modalidade)
        for _ in range(config.quantidade):
            jogos.append(
                gerar_um(
                    modalidade,
                    config.dezenas,
                    usados,
                    rng,
                    linha=linha,
                )
            )
            linha += 1
    return jogos


def completar_ate_limite(
    existentes: list[Jogo],
    modalidade: Modalidade,
    configs: list[Configuracao],
    limite: int,
    rng: random.Random | None = None,
) -> list[Jogo]:
    base = list(existentes)
    if limite <= 0:
        return base
    if len(base) >= limite:
        return base[:limite]
    falta = limite - len(base)
    usados = {chave_jogo(jogo, modalidade) for jogo in base}
    recorte = aplicar_configs_ao_restante(
        configs, falta, dezenas_padrao=modalidade.min_dezenas
    )
    if not recorte:
        recorte = [Configuracao(modalidade.min_dezenas, falta)]
    gerados = gerar_jogos(
        modalidade,
        recorte,
        vistos=usados,
        rng=rng,
        linha_inicio=10_000,
    )
    return base + gerados


MODOS_COMPLETAR = ("valor", "quantidade")
LIMITE_SURPRESINHAS = 500


def _centavos(valor: float) -> int:
    return int(round(float(valor) * 100))


def _preco_jogo(jogo: Jogo, modalidade: Modalidade) -> float:
    try:
        return preco_volante(modalidade, len(jogo.dezenas))
    except ValueError as exc:
        raise GeradorError(
            f"não sei o preço de {modalidade.nome} para completar o carrinho"
        ) from exc


def gerar_simples_inedito(
    modalidade: Modalidade,
    vistos: set[tuple],
    rng: random.Random | None = None,
    *,
    linha: int = 0,
) -> Jogo:
    """Gera um jogo simples (mínimo de dezenas) que ainda não está no conjunto."""
    rng = rng or random.Random()
    validar_configuracao(Configuracao(modalidade.min_dezenas, 1), modalidade)
    universo = list(range(modalidade.dezena_min, modalidade.dezena_max + 1))
    for _ in range(20_000):
        dezenas = sorted(rng.sample(universo, modalidade.min_dezenas))
        ident = "".join(f"{n:0{modalidade.largura_digitos}d}" for n in dezenas)
        jogo = Jogo(
            identificador=ident,
            dezenas=dezenas,
            linha=linha,
            extras=_extras_aleatorios(modalidade, rng),
            numeros_brutos=ident,
        )
        chave = chave_aposta(jogo, modalidade)
        if chave in vistos:
            continue
        vistos.add(chave)
        return jogo
    raise GeradorError(
        "não consegui gerar um jogo inédito; o espaço de combinações esgotou")


def completar_com_surpresinhas(
    existentes: list[Jogo],
    modalidade: Modalidade,
    *,
    teto: float,
    modo: str,
    quantidade: int | None = None,
    teimosinha: int = 0,
    rng: random.Random | None = None,
    limite: int = LIMITE_SURPRESINHAS,
) -> dict[str, object]:
    """Completa o carrinho com surpresinhas simples, sem passar do teto.

    modo ``valor``: gera até o próximo jogo ultrapassar o teto.
    modo ``quantidade``: gera até o carrinho ter ``quantidade`` jogos,
    parando antes se o próximo jogo passar do teto.
    """
    if not pode_gerar(modalidade):
        raise GeradorError(
            f"{modalidade.nome} não tem gerador aleatório nesta versão."
        )
    modo_limpo = str(modo or "").strip().lower()
    if modo_limpo not in MODOS_COMPLETAR:
        raise GeradorError("escolha completar até o valor ou até a quantidade de jogos")
    teto_n = float(teto or 0)
    if teto_n <= 0:
        raise GeradorError("informe um teto maior que zero")
    teimosinha_n = max(0, int(teimosinha or 0))
    alvo = None
    if modo_limpo == "quantidade":
        try:
            alvo = int(quantidade or 0)
        except (TypeError, ValueError) as exc:
            raise GeradorError("informe a quantidade de jogos") from exc
        if alvo < 1:
            raise GeradorError("a quantidade de jogos precisa ser pelo menos 1")

    base = list(existentes)
    preco_atual = sum(_preco_jogo(jogo, modalidade) for jogo in base)
    total_atual = custo_com_teimosinha(preco_atual, teimosinha_n)
    if _centavos(total_atual) > _centavos(teto_n):
        raise GeradorError(
            "o carrinho já passa do teto informado; remova jogos ou aumente o teto"
        )

    try:
        preco_simples = preco_volante(modalidade, modalidade.min_dezenas)
    except ValueError as exc:
        raise GeradorError(
            f"não sei o preço de {modalidade.nome} para completar o carrinho"
        ) from exc
    vistos = {chave_aposta(jogo, modalidade) for jogo in base}
    rng = rng or random.Random()
    novos: list[Jogo] = []
    limitado_pelo_teto = False
    linha = 20_000

    while True:
        if modo_limpo == "quantidade" and alvo is not None and len(base) >= alvo:
            break
        if len(novos) >= max(1, int(limite or LIMITE_SURPRESINHAS)):
            limitado_pelo_teto = (
                modo_limpo == "quantidade"
                and alvo is not None
                and len(base) < alvo
            )
            break
        proximo_preco = preco_atual + preco_simples
        proximo_total = custo_com_teimosinha(proximo_preco, teimosinha_n)
        if _centavos(proximo_total) > _centavos(teto_n):
            limitado_pelo_teto = True
            break
        jogo = gerar_simples_inedito(modalidade, vistos, rng, linha=linha)
        novos.append(jogo)
        base.append(jogo)
        preco_atual = proximo_preco
        linha += 1

    total_final = custo_com_teimosinha(preco_atual, teimosinha_n)
    return {
        "jogos": novos,
        "todos": base,
        "quantidade": len(novos),
        "total_jogos": len(base),
        "preco": preco_atual,
        "total": total_final,
        "teto": teto_n,
        "limitado_pelo_teto": limitado_pelo_teto,
        "modo": modo_limpo,
    }
