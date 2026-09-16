"""Modalidades oficiais do Loterias Online da Caixa."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Modalidade:
    chave: str
    nome: str
    menu_id: str
    hash_path: str
    api_slug: str
    min_dezenas: int
    max_dezenas: int
    dezena_min: int
    dezena_max: int
    largura_digitos: int = 2
    extra: str | None = None
    especial: bool = False

    @property
    def descricao_faixa(self) -> str:
        if self.extra == "colunas":
            return (
                f"{self.min_dezenas} colunas, dígitos de "
                f"{self.dezena_min} a {self.dezena_max}"
            )
        if self.extra == "loteca":
            return "14 jogos (1, X ou 2; duplo/triplo com XXX)"
        return (
            f"{self.min_dezenas} a {self.max_dezenas} dezenas, "
            f"de {self.dezena_min:02d} a {self.dezena_max:02d}"
        )


MEGA_SENA = Modalidade(
    chave="mega-sena",
    nome="Mega-Sena",
    menu_id="Mega-Sena",
    hash_path="mega-sena",
    api_slug="megasena",
    min_dezenas=6,
    max_dezenas=15,
    dezena_min=1,
    dezena_max=60,
)

LOTOFACIL = Modalidade(
    chave="lotofacil",
    nome="Lotofácil",
    menu_id="Lotofacil",
    hash_path="lotofacil",
    api_slug="lotofacil",
    min_dezenas=15,
    max_dezenas=20,
    dezena_min=1,
    dezena_max=25,
)

QUINA = Modalidade(
    chave="quina",
    nome="Quina",
    menu_id="Quina",
    hash_path="quina",
    api_slug="quina",
    min_dezenas=5,
    max_dezenas=15,
    dezena_min=1,
    dezena_max=80,
)

LOTOMANIA = Modalidade(
    chave="lotomania",
    nome="Lotomania",
    menu_id="Lotomania",
    hash_path="lotomania",
    api_slug="lotomania",
    min_dezenas=50,
    max_dezenas=50,
    dezena_min=0,
    dezena_max=99,
)

DUPLA_SENA = Modalidade(
    chave="dupla-sena",
    nome="Dupla Sena",
    menu_id="Dupla-Sena",
    hash_path="dupla-sena",
    api_slug="duplasena",
    min_dezenas=6,
    max_dezenas=15,
    dezena_min=1,
    dezena_max=50,
)

DIA_DE_SORTE = Modalidade(
    chave="dia-de-sorte",
    nome="Dia de Sorte",
    menu_id="Dia-de-Sorte",
    hash_path="dia-de-sorte",
    api_slug="diadesorte",
    min_dezenas=7,
    max_dezenas=15,
    dezena_min=1,
    dezena_max=31,
    extra="mes",
)

TIMEMANIA = Modalidade(
    chave="timemania",
    nome="Timemania",
    menu_id="Timemania",
    hash_path="timemania",
    api_slug="timemania",
    min_dezenas=10,
    max_dezenas=10,
    dezena_min=1,
    dezena_max=80,
    extra="time",
)

MAIS_MILIONARIA = Modalidade(
    chave="mais-milionaria",
    nome="+Milionária",
    menu_id="Mais-Milionaria",
    hash_path="maismilionaria",
    api_slug="maismilionaria",
    min_dezenas=6,
    max_dezenas=12,
    dezena_min=1,
    dezena_max=50,
    extra="trevos",
)

SUPER_SETE = Modalidade(
    chave="super-sete",
    nome="Super Sete",
    menu_id="Super-Sete",
    hash_path="supersete",
    api_slug="supersete",
    min_dezenas=7,
    max_dezenas=21,
    dezena_min=0,
    dezena_max=9,
    largura_digitos=1,
    extra="colunas",
)

LOTECA = Modalidade(
    chave="loteca",
    nome="Loteca",
    menu_id="Loteca",
    hash_path="loteca",
    api_slug="loteca",
    min_dezenas=14,
    max_dezenas=14,
    dezena_min=1,
    dezena_max=2,
    largura_digitos=1,
    extra="loteca",
)

MEGA_DA_VIRADA = Modalidade(
    chave="mega-da-virada",
    nome="Mega da Virada",
    menu_id="data-jogo-mega-sena-especial",
    hash_path="mega-sena/especial",
    api_slug="megasena",
    min_dezenas=6,
    max_dezenas=15,
    dezena_min=1,
    dezena_max=60,
    especial=True,
)

LOTOFACIL_INDEPENDENCIA = Modalidade(
    chave="lotofacil-independencia",
    nome="Lotofácil da Independência",
    menu_id="data-jogo-lotofacil-especial",
    hash_path="lotofacil/especial",
    api_slug="lotofacil",
    min_dezenas=15,
    max_dezenas=20,
    dezena_min=1,
    dezena_max=25,
    especial=True,
)

QUINA_SAO_JOAO = Modalidade(
    chave="quina-sao-joao",
    nome="Quina de São João",
    menu_id="data-jogo-quina-especial",
    hash_path="quina/especial",
    api_slug="quina",
    min_dezenas=5,
    max_dezenas=15,
    dezena_min=1,
    dezena_max=80,
    especial=True,
)

MODALIDADES: tuple[Modalidade, ...] = (
    MEGA_SENA,
    LOTOFACIL,
    QUINA,
    LOTOMANIA,
    DUPLA_SENA,
    DIA_DE_SORTE,
    TIMEMANIA,
    MAIS_MILIONARIA,
    SUPER_SETE,
    LOTECA,
    MEGA_DA_VIRADA,
    LOTOFACIL_INDEPENDENCIA,
    QUINA_SAO_JOAO,
)

_ALIASES = {
    "megasena": "mega-sena",
    "mega": "mega-sena",
    "mega sena": "mega-sena",
    "lotofacil": "lotofacil",
    "loto facil": "lotofacil",
    "loto-facil": "lotofacil",
    "quina": "quina",
    "lotomania": "lotomania",
    "duplasena": "dupla-sena",
    "dupla sena": "dupla-sena",
    "dia de sorte": "dia-de-sorte",
    "diadesorte": "dia-de-sorte",
    "timemania": "timemania",
    "mais milionaria": "mais-milionaria",
    "+milionaria": "mais-milionaria",
    "maismilionaria": "mais-milionaria",
    "milionaria": "mais-milionaria",
    "super sete": "super-sete",
    "supersete": "super-sete",
    "loteca": "loteca",
    "mega da virada": "mega-da-virada",
    "virada": "mega-da-virada",
    "lotofacil da independencia": "lotofacil-independencia",
    "lotofacil independencia": "lotofacil-independencia",
    "lotofacil especial": "lotofacil-independencia",
    "independencia": "lotofacil-independencia",
    "quina de sao joao": "quina-sao-joao",
    "quina especial": "quina-sao-joao",
    "sao joao": "quina-sao-joao",
    "mega sena especial": "mega-da-virada",
}


def _normalizar(texto: str) -> str:
    import unicodedata

    nfkd = unicodedata.normalize("NFKD", texto.strip().lower())
    sem_acento = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return " ".join(sem_acento.replace("_", " ").replace("/", " ").split())


def obter_modalidade(identificador: str) -> Modalidade:
    chave = _normalizar(identificador)
    chave = _ALIASES.get(chave, chave.replace(" ", "-"))
    for modalidade in MODALIDADES:
        if modalidade.chave == chave:
            return modalidade
        if _normalizar(modalidade.nome) == _normalizar(identificador):
            return modalidade
    opcoes = ", ".join(m.chave for m in MODALIDADES)
    raise ValueError(
        f"Modalidade desconhecida: {identificador!r}. Use uma de: {opcoes}")


def listar_modalidades() -> tuple[Modalidade, ...]:
    return MODALIDADES


def especial_de(modalidade: Modalidade) -> Modalidade | None:
    """Concurso especial da mesma família (Lotofácil → Independência, etc.)."""
    if modalidade.especial:
        return None
    for candidata in MODALIDADES:
        if candidata.especial and candidata.api_slug == modalidade.api_slug:
            return candidata
    return None


def parse_data_br(texto: str | None) -> date | None:
    if not texto:
        return None
    achado = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", str(texto).strip())
    if not achado:
        return None
    dia, mes, ano = (int(achado.group(1)), int(
        achado.group(2)), int(achado.group(3)))
    try:
        return date(ano, mes, dia)
    except ValueError:
        return None


def concurso_atual_da_serie(
    ultimo_sorteado: int,
    proximo: int | None = None,
) -> int:
    """O concurso em aberto é o próximo após o último sorteio publicado."""
    if proximo is not None and int(proximo) > int(ultimo_sorteado):
        return int(proximo)
    return int(ultimo_sorteado) + 1


def modalidade_para_concurso(
    modalidade: Modalidade,
    concurso: int | None,
    *,
    data_ultimo: str | None = None,
    data_proximo: str | None = None,
) -> Modalidade:
    """Troca para Independência / Virada / São João quando o concurso atual for o especial."""
    if modalidade.especial:
        return modalidade
    especial = especial_de(modalidade)
    if especial is None or concurso is None:
        return modalidade
    proximo = parse_data_br(data_proximo)
    ultimo = parse_data_br(data_ultimo)
    if proximo is None:
        return modalidade
    intervalo = (proximo - ultimo).days if ultimo else 0
    if especial.chave == "lotofacil-independencia":
        if proximo.month == 9 and intervalo >= 5:
            return especial
    elif especial.chave == "mega-da-virada":
        if proximo.month == 12 and (proximo.day >= 28 or intervalo >= 5):
            return especial
    elif especial.chave == "quina-sao-joao":
        if proximo.month == 6 and (20 <= proximo.day <= 30 or intervalo >= 5):
            return especial
    return modalidade


MESES = {
    "jan": 1,
    "janeiro": 1,
    "fev": 2,
    "fevereiro": 2,
    "mar": 3,
    "marco": 3,
    "abr": 4,
    "abril": 4,
    "mai": 5,
    "maio": 5,
    "jun": 6,
    "junho": 6,
    "jul": 7,
    "julho": 7,
    "ago": 8,
    "agosto": 8,
    "set": 9,
    "setembro": 9,
    "out": 10,
    "outubro": 10,
    "nov": 11,
    "novembro": 11,
    "dez": 12,
    "dezembro": 12,
}
