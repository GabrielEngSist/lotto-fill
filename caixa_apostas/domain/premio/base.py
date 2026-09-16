"""Implementação base: conferir o jogo e aplicar o prêmio da estratégia."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.domain.premio.acertos import acertos_jogo, premios_do_jogo
from caixa_apostas.domain.premio.comum import (
    achar_media,
    ganhadores_inteiro,
    passo_de_media,
    resumo_regras,
)
from caixa_apostas.domain.premio.interface import EstrategiaCalculo
from caixa_apostas.domain.premio.tipos import FaixaRateio, ResultadoCalculo, ResultadoFaixa
from caixa_apostas.domain.modalidade import Modalidade, obter_modalidade
from caixa_apostas.domain.simulacao import formatar_reais


class BaseEstrategia(EstrategiaCalculo):
    chave = ""
    nome = ""
    especializadas = False

    def regras_texto(self, concurso: int | None = None) -> list[str]:
        return [
            "Ainda uso a fatia histórica de cada faixa sobre o prêmio atual.",
            "Ganhadores: média dos últimos N concursos, arredondada para baixo.",
        ]

    def aplicar_premio(
        self,
        medias: list[dict[str, Any]],
        premio: float | None,
        concurso: int | None = None,
    ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        passos = []
        saida = []
        total = float(premio) if premio else 0.0
        for media in medias:
            copia = dict(media)
            g = ganhadores_inteiro(
                copia.get("ganhadores_inteiro", copia.get("ganhadores_medio")))
            copia["ganhadores_inteiro"] = g
            copia["ganhadores_formatado"] = f"{g:,}".replace(",", ".")
            if premio:
                fatia = total * float(copia.get("fatia_pct") or 0.0)
                copia["fatia_media"] = fatia
                copia["premio_medio"] = fatia / g if g else fatia
                copia["premio_se_entrar"] = fatia / (g + 1.0)
                copia["tipo_regra"] = "fatia_historica"
                copia["regra"] = (
                    f"{float(copia.get('fatia_pct') or 0) * 100:.1f}% do prêmio"
                    f" ÷ {g} ganhador(es)"
                )
                copia["fatia_formatada"] = formatar_reais(fatia)
                copia["premio_medio_formatado"] = formatar_reais(
                    copia["premio_medio"])
                copia["premio_se_entrar_formatado"] = formatar_reais(
                    copia["premio_se_entrar"])
            else:
                copia.setdefault("tipo_regra", "historico")
                copia.setdefault(
                    "regra", "Média histórica (informe o prêmio atual)")
            saida.append(copia)
            passos.append(passo_de_media(copia))
        resumo = resumo_regras(
            chave=self.chave,
            nome=self.nome,
            especializada=self.especializadas,
            premio=premio,
            concurso=concurso,
            regras=self.regras_texto(concurso),
            passos=passos,
            observacao="Estratégia genérica: fatia histórica × prêmio atual. Regras próprias ainda não cadastradas.",
        )
        return saida, resumo

    def calcular(
        self,
        concurso: int | None,
        jogo: Jogo,
        sorteadas: Sequence[int],
        *,
        modalidade: Modalidade | str | None = None,
        premio_atual: float | None = None,
        medias: Sequence[dict[str, Any]] | None = None,
        dezenas2: Sequence[int] | None = None,
        mes: int | None = None,
        time: int | None = None,
        time_nome: str | None = None,
        trevos: Sequence[int] | None = None,
        rateio: Sequence[FaixaRateio] | None = None,
        cotas: int = 1,
    ) -> ResultadoCalculo:
        modalidade_ok = self._resolver_modalidade(modalidade)
        sorteio = [int(n) for n in sorteadas]
        segundo = [int(n) for n in (dezenas2 or [])]
        premios = premios_do_jogo(
            jogo,
            modalidade_ok,
            sorteio,
            segundo=segundo,
            mes=mes,
            time=time,
            time_nome=time_nome,
            trevos=list(trevos or []),
            rateio=list(rateio or []),
        )
        medias_lista = [dict(m) for m in (medias or [])]
        ja_tem_premio = any(
            media.get("premio_medio") is not None for media in medias_lista
        )
        if premio_atual is not None or not ja_tem_premio:
            unidades, regras = self.aplicar_premio(
                medias_lista, premio_atual, concurso)
            dividir_cotas = True
        else:
            unidades = medias_lista
            regras = resumo_regras(
                chave=self.chave,
                nome=self.nome,
                especializada=self.especializadas,
                premio=None,
                concurso=concurso,
                regras=self.regras_texto(concurso),
                passos=[passo_de_media(media) for media in unidades],
            )
            dividir_cotas = False
        pessoas = max(1, int(cotas or 1))
        faixas: list[ResultadoFaixa] = []
        projetado = 0.0
        for premio in premios:
            if not premio["quantidade"]:
                continue
            media = achar_media(unidades, str(premio["descricao"]))
            if media and media.get("premio_medio") is not None:
                unitario = float(media["premio_medio"])
                regra = str(media.get("regra") or "")
                tipo = str(media.get("tipo_regra") or "")
            else:
                unitario = float(premio["valor_unitario"] or 0)
                regra = "Valor do rateio publicado"
                tipo = "rateio"
            if dividir_cotas and pessoas > 1:
                unitario = unitario / pessoas
            faixa = ResultadoFaixa(
                descricao=str(premio["descricao"]),
                quantidade=int(premio["quantidade"]),
                valor_unitario=unitario,
                regra=regra,
                tipo_regra=tipo,
            )
            projetado += faixa.total
            faixas.append(faixa)
        acertos = acertos_jogo(jogo, modalidade_ok, sorteio)
        acertos2 = acertos_jogo(jogo, modalidade_ok,
                                segundo) if segundo else None
        return ResultadoCalculo(
            concurso=concurso,
            acertos=acertos,
            acertos2=acertos2,
            contemplado=bool(faixas),
            faixas=faixas,
            projetado=projetado,
            regras=regras,
        )

    def _resolver_modalidade(
        self,
        modalidade: Modalidade | str | None,
    ) -> Modalidade:
        if isinstance(modalidade, Modalidade):
            return modalidade
        if modalidade:
            return obter_modalidade(str(modalidade))
        if self.chave:
            return obter_modalidade(self.chave)
        raise ValueError("informe a modalidade para calcular o prêmio")
