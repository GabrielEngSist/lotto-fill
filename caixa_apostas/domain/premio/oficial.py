"""Motor oficial: o prêmio informado é a 1ª faixa; o reverso estima a arrecadação."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from caixa_apostas.domain.premio.acertos import alvo_faixa
from caixa_apostas.domain.premio.base import BaseEstrategia
from caixa_apostas.domain.premio.comum import (
    acertos_da_descricao,
    ganhadores_inteiro,
    passo_de_media,
    preencher_faixa,
    resumo_regras,
)
from caixa_apostas.domain.simulacao import formatar_reais

PCT_NUMERICO = 0.4379
PCT_TIMEMANIA = 0.50
PCT_LOTECA = 0.55


def concurso_final_05(concurso: int | None) -> bool:
    return bool(concurso) and int(concurso) % 5 == 0


def concurso_final_5(concurso: int | None) -> bool:
    return bool(concurso) and int(concurso) % 10 == 5


@dataclass
class FaixaOficial:
    descricao: str
    acertos: int | None = None
    tipo: str = "percentual_bruto"
    valor_fixo: float | None = None
    percentual: float | None = None
    extra: str = ""
    principal: bool = False

    def casa(self, descricao: str) -> bool:
        texto = descricao or ""
        baixa = texto.lower()
        if self.extra == "mes":
            return "mês" in baixa or "mes da sorte" in baixa
        if self.extra == "time":
            return "time" in baixa
        segundo = "(2º" in baixa or "(2o" in baixa or "segundo sorteio" in baixa
        if (self.extra == "segundo") != segundo:
            return False
        acertos = acertos_da_descricao(texto)
        if acertos is None:
            parsed = alvo_faixa(texto)
            acertos = parsed[0] if parsed else None
        if self.acertos == 0:
            if "trevo" in baixa:
                return False
            return acertos == 0 or "nenhum" in baixa
        if self.acertos != acertos:
            return False
        if self.extra in {"2 trevos", "1 trevo", "1 ou nenhum"}:
            return _trevo_compativel(baixa, self.extra)
        return True


class EstrategiaOficial(BaseEstrategia):
    especializadas = True
    pct_arrecadacao = PCT_NUMERICO
    pct_reserva = 0.0

    def faixas_do(self, concurso: int | None = None) -> list[FaixaOficial]:
        return []

    def aplicar_premio(
        self,
        medias: list[dict[str, Any]],
        premio: float | None,
        concurso: int | None = None,
    ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        faixas = self.faixas_do(concurso)
        por_faixa = [_media_da_faixa(faixa, medias) for faixa in faixas]
        ganhadores = [
            ganhadores_inteiro(media.get("ganhadores_inteiro", media.get("ganhadores_medio")))
            for media in por_faixa
        ]
        pago_fixo = 0.0
        for faixa, g in zip(faixas, ganhadores):
            if faixa.tipo == "fixo" and faixa.valor_fixo:
                pago_fixo += faixa.valor_fixo * g

        principal = next((f for f in faixas if f.principal), None)
        pct_principal = (principal.percentual or 0.0) if principal else 0.0
        arrecadacao = None
        premio_bruto = None
        apos_reserva = None
        restante = None
        if premio and pct_principal:
            if principal and principal.tipo == "percentual_restante":
                restante = float(premio) / pct_principal
                apos_reserva = restante + pago_fixo
            else:
                apos_reserva = float(premio) / pct_principal
                restante = max(0.0, apos_reserva - pago_fixo)
            fator_reserva = max(1e-12, 1.0 - self.pct_reserva)
            premio_bruto = apos_reserva / fator_reserva
            arrecadacao = premio_bruto / self.pct_arrecadacao if self.pct_arrecadacao else None

        passos: list[dict[str, Any]] = []
        if premio:
            passos.append(_passo(
                "Prêmio informado (1ª faixa)",
                "Estimativa da faixa principal — reverso até a arrecadação",
                fatia=float(premio),
                premio=float(premio),
            ))
            if pago_fixo:
                passos.append(_passo(
                    "Pago em faixas fixas",
                    "Ganhadores médios (piso) × valor fixo oficial",
                    fatia=pago_fixo,
                ))
            if restante is not None:
                passos.append(_passo(
                    "Valor restante após fixos",
                    "Prêmio bruto (após reserva) − faixas fixas",
                    fatia=restante,
                ))
            if premio_bruto is not None:
                passos.append(_passo(
                    "Prêmio bruto",
                    f"{self.pct_arrecadacao:.2%} da arrecadação",
                    fatia=premio_bruto,
                ))
            if arrecadacao is not None:
                passos.append(_passo(
                    "Arrecadação estimada",
                    f"Prêmio bruto ÷ {self.pct_arrecadacao:.2%}",
                    fatia=arrecadacao,
                ))
            if self.pct_reserva and premio_bruto is not None:
                passos.append(_passo(
                    "Reserva garantidora",
                    f"{self.pct_reserva:.0%} do prêmio bruto",
                    fatia=premio_bruto * self.pct_reserva,
                ))

        saida: list[dict[str, Any]] = []
        usados: set[int] = set()
        for faixa, base, g in zip(faixas, por_faixa, ganhadores):
            usados.add(id(base))
            if faixa.tipo == "fixo":
                unitario = float(faixa.valor_fixo or 0.0)
                fatia = unitario * g
                copia = preencher_faixa(
                    base,
                    premio_unitario=unitario,
                    fatia=fatia,
                    ganhadores=g,
                    tipo="fixo",
                    regra=f"Fixo {formatar_reais(unitario)} por prêmio",
                )
            elif premio is None or restante is None or premio_bruto is None:
                copia = dict(base)
                copia["ganhadores_inteiro"] = g
                copia["ganhadores_formatado"] = f"{g:,}".replace(",", ".")
                copia["tipo_regra"] = faixa.tipo
                copia["regra"] = (
                    f"{(faixa.percentual or 0) * 100:.0f}% "
                    + ("do restante" if faixa.tipo == "percentual_restante" else "do prêmio bruto")
                    + " — informe o prêmio da 1ª faixa"
                )
            else:
                pct = faixa.percentual or 0.0
                fatia = (restante if faixa.tipo == "percentual_restante" else premio_bruto) * pct
                unitario = fatia / g if g else fatia
                rotulo = (
                    f"{pct:.0%} do restante após fixos"
                    if faixa.tipo == "percentual_restante"
                    else f"{pct:.0%} do prêmio bruto"
                )
                copia = preencher_faixa(
                    base,
                    premio_unitario=unitario,
                    fatia=fatia,
                    ganhadores=g,
                    tipo=faixa.tipo,
                    regra=rotulo,
                    percentual=pct,
                )
            saida.append(copia)
            passos.append(passo_de_media(copia, pago=copia.get("fatia_media")))

        for media in medias:
            if id(media) in usados:
                continue
            if any(faixa.casa(str(media.get("descricao") or "")) for faixa in faixas):
                continue
            extra = dict(media)
            extra["ganhadores_inteiro"] = ganhadores_inteiro(
                extra.get("ganhadores_inteiro", extra.get("ganhadores_medio")))
            extra["ganhadores_formatado"] = (
                f"{extra['ganhadores_inteiro']:,}".replace(",", "."))
            saida.append(extra)

        extra_resumo: dict[str, Any] = {
            "premio_informado": premio,
            "premio_informado_formatado": formatar_reais(premio) if premio else None,
            "pago_fixo": pago_fixo,
            "pago_fixo_formatado": formatar_reais(pago_fixo),
            "restante": restante,
            "restante_formatado": formatar_reais(restante) if restante is not None else None,
            "premio_bruto": premio_bruto,
            "premio_bruto_formatado": formatar_reais(premio_bruto) if premio_bruto is not None else None,
            "arrecadacao": arrecadacao,
            "arrecadacao_formatada": formatar_reais(arrecadacao) if arrecadacao is not None else None,
            "pct_arrecadacao": self.pct_arrecadacao,
            "pct_arrecadacao_formatada": f"{self.pct_arrecadacao * 100:.2f}%".replace(".", ","),
        }
        return saida, resumo_regras(
            chave=self.chave,
            nome=self.nome,
            especializada=True,
            premio=premio,
            concurso=concurso,
            regras=self.regras_texto(concurso),
            passos=passos,
            observacao=self._observacao(concurso),
            **extra_resumo,
        )

    def _observacao(self, concurso: int | None = None) -> str:
        return (
            "O valor informado é a 1ª faixa (estimativa da Caixa). "
            "O cálculo reverso estima a arrecadação e o prêmio bruto; "
            "as outras faixas saem das regras oficiais."
        )


def _media_da_faixa(faixa: FaixaOficial, medias: list[dict[str, Any]]) -> dict[str, Any]:
    achados = [m for m in medias if faixa.casa(str(m.get("descricao") or ""))]
    if not achados:
        return {
            "faixa": 0,
            "descricao": faixa.descricao,
            "ganhadores_medio": 0.0,
            "ganhadores_inteiro": 0,
            "fatia_pct": 0.0,
        }
    if len(achados) == 1:
        copia = dict(achados[0])
        copia["descricao"] = faixa.descricao
        return copia
    ganhadores = sum(float(m.get("ganhadores_medio") or 0) for m in achados)
    return {
        "faixa": 0,
        "descricao": faixa.descricao,
        "ganhadores_medio": ganhadores,
        "ganhadores_inteiro": ganhadores_inteiro(ganhadores),
        "fatia_pct": 0.0,
    }


def _trevo_compativel(baixa: str, extra: str) -> bool:
    if extra == "2 trevos":
        return "2 trevo" in baixa
    if extra == "1 trevo":
        return "1 trevo" in baixa and "nenhum" not in baixa and "2 trevo" not in baixa
    if extra == "1 ou nenhum":
        return (
            "1 ou nenhum" in baixa
            or ("nenhum" in baixa and "2 trevo" not in baixa)
            or ("1 trevo" in baixa and "2 trevo" not in baixa)
        )
    return False


def _passo(descricao: str, regra: str, *, fatia: float | None = None, premio: float | None = None) -> dict[str, Any]:
    return {
        "descricao": descricao,
        "tipo": "etapa",
        "regra": regra,
        "ganhadores": None,
        "ganhadores_formatado": "—",
        "fatia": fatia,
        "fatia_formatada": formatar_reais(fatia) if fatia is not None else "—",
        "premio": premio,
        "premio_formatado": formatar_reais(premio) if premio is not None else "—",
    }
