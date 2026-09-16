"""Volante de aposta — entidade de domínio."""

from __future__ import annotations

from dataclasses import dataclass, field

from caixa_apostas.domain.modalidade import Modalidade


@dataclass
class Jogo:
    identificador: str
    dezenas: list[int]
    linha: int
    extras: dict[str, object] = field(default_factory=dict)
    numeros_brutos: str = ""

    def dezenas_formatadas(self, largura: int = 2) -> str:
        return " ".join(f"{n:0{largura}d}" for n in self.dezenas)


@dataclass
class ResultadoLeitura:
    jogos: list[Jogo]
    avisos: list[str]
    erros: list[str]


@dataclass
class ResultadoLeitura:
    jogos: list[Jogo]
    avisos: list[str]
    erros: list[str]


def chave_aposta(jogo: Jogo, modalidade: Modalidade) -> tuple:
    """Identifica um volante para não importar o mesmo jogo duas vezes."""
    if modalidade.extra == "loteca":
        return ("loteca", tuple(jogo.extras.get("loteca") or []))
    dezenas = tuple(jogo.dezenas) if modalidade.extra == "colunas" else tuple(
        sorted(jogo.dezenas))
    extra: tuple = ()
    if modalidade.extra == "mes":
        extra = ("mes", jogo.extras.get("mes"))
    elif modalidade.extra == "time":
        extra = ("time", jogo.extras.get("time"))
    elif modalidade.extra == "trevos":
        extra = ("trevos", tuple(sorted(int(t)
                 for t in (jogo.extras.get("trevos") or []))))
    return (dezenas, extra)


def validar_jogos(
    jogos: list[Jogo],
    modalidade: Modalidade,
    existentes: list[Jogo] | None = None,
) -> tuple[list[Jogo], list[str], list[str]]:
    validos: list[Jogo] = []
    erros: list[str] = []
    avisos: list[str] = []
    vistos = {chave_aposta(j, modalidade) for j in (existentes or [])}

    for jogo in jogos:
        if modalidade.extra == "loteca":
            palpites = jogo.extras.get("loteca") or []
            if len(palpites) != 14:
                erros.append(
                    f"linha {jogo.linha} ({jogo.identificador}): "
                    f"Loteca exige 14 palpites, veio {len(palpites)}"
                )
                continue
            chave = chave_aposta(jogo, modalidade)
            if chave in vistos:
                avisos.append(
                    f"linha {jogo.linha} ({jogo.identificador}): "
                    "aposta repetida, ignorada"
                )
                continue
            vistos.add(chave)
            validos.append(jogo)
            continue

        qtd = len(jogo.dezenas)
        if qtd < modalidade.min_dezenas or qtd > modalidade.max_dezenas:
            erros.append(
                f"linha {jogo.linha} ({jogo.identificador}): "
                f"{qtd} dezenas, esperado {modalidade.min_dezenas}"
                f"–{modalidade.max_dezenas} para {modalidade.nome}"
            )
            continue

        fora = [
            n
            for n in jogo.dezenas
            if n < modalidade.dezena_min or n > modalidade.dezena_max
        ]
        if fora:
            erros.append(
                f"linha {jogo.linha} ({jogo.identificador}): "
                f"dezenas fora da faixa {modalidade.dezena_min}–"
                f"{modalidade.dezena_max}: {fora}"
            )
            continue

        if modalidade.extra != "colunas":
            unicos = list(dict.fromkeys(jogo.dezenas))
            if len(unicos) != len(jogo.dezenas):
                erros.append(
                    f"linha {jogo.linha} ({jogo.identificador}): dezenas repetidas"
                )
                continue

        chave = chave_aposta(jogo, modalidade)
        if chave in vistos:
            avisos.append(
                f"linha {jogo.linha} ({jogo.identificador}): "
                "aposta repetida, ignorada"
            )
            continue
        vistos.add(chave)

        if modalidade.extra == "mes":
            mes = jogo.extras.get("mes")
            if mes is None:
                erros.append(
                    f"linha {jogo.linha} ({jogo.identificador}): "
                    "Dia de Sorte exige coluna Mes (1–12 ou JAN–DEZ)"
                )
                continue
            if not isinstance(mes, int) or not 1 <= mes <= 12:
                erros.append(
                    f"linha {jogo.linha} ({jogo.identificador}): mês inválido {mes!r}"
                )
                continue

        if modalidade.extra == "time":
            time = jogo.extras.get("time")
            if time is None:
                erros.append(
                    f"linha {jogo.linha} ({jogo.identificador}): "
                    "Timemania exige coluna Time (1–80)"
                )
                continue
            if not isinstance(time, int) or not 1 <= time <= 80:
                erros.append(
                    f"linha {jogo.linha} ({jogo.identificador}): time inválido {time!r}"
                )
                continue

        if modalidade.extra == "trevos":
            trevos = jogo.extras.get("trevos") or []
            if not isinstance(trevos, list) or len(trevos) < 2:
                erros.append(
                    f"linha {jogo.linha} ({jogo.identificador}): "
                    "+Milionária exige ao menos 2 trevos (coluna Trevos)"
                )
                continue
            if any(t < 1 or t > 6 for t in trevos):
                erros.append(
                    f"linha {jogo.linha} ({jogo.identificador}): trevos devem ser 1–6"
                )
                continue

        validos.append(jogo)

    return validos, erros, avisos
