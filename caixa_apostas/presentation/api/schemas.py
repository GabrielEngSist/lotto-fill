"""Contratos HTTP (Pydantic) da API local do Lotto Fill."""

from __future__ import annotations

from typing import Any, Optional, Union

from pydantic import BaseModel, ConfigDict, Field


class ModeloFlexivel(BaseModel):
    model_config = ConfigDict(extra="allow")


class JogoIn(ModeloFlexivel):
    identificador: str = ""
    dezenas: list[int] = Field(default_factory=list)
    extras: dict[str, Any] = Field(default_factory=dict)
    linha: int = 0
    numeros_brutos: str = ""


class ModalidadeRef(ModeloFlexivel):
    modalidade: str = "lotofacil"


class ParseCsvIn(ModalidadeRef):
    csv: str = ""
    nome: str = "planilha.csv"
    existentes: list[JogoIn] = Field(default_factory=list)


class SurpresinhaIn(ModalidadeRef):
    dezenas: Optional[int] = None
    quantidade: int = 1
    existentes: list[JogoIn] = Field(default_factory=list)


class CompletarSurpresinhasIn(ModalidadeRef):
    jogos: list[JogoIn] = Field(default_factory=list)
    teto: float = 0
    modo: str = "valor"
    quantidade: Optional[int] = None
    teimosinha: int = 0


class CarrinhoIn(ModalidadeRef):
    jogos: list[JogoIn] = Field(default_factory=list)
    teimosinha: int = 0
    cotas: int = 1
    nome: str = ""
    salvar_favorito: bool = True
    origem: str = "manual"
    id: Optional[int] = None


class ResultadoIn(ModalidadeRef):
    concurso: Optional[Union[int, str]] = None


class ConferirIn(CarrinhoIn):
    dezenas: list[int] = Field(default_factory=list)
    dezenas2: list[int] = Field(default_factory=list)
    mes: Optional[int] = None
    time: Optional[int] = None
    time_nome: Optional[str] = None
    trevos: list[int] = Field(default_factory=list)
    rateio: Optional[list[dict[str, Any]]] = None
    premio_atual: Optional[Union[str, float]] = None
    concurso: Optional[Union[int, str]] = None
    medias: Optional[list[dict[str, Any]]] = None


class EstimarIn(CarrinhoIn):
    quantidade: int = 10
    ultimo: Optional[Union[int, str]] = None
    premio_atual: Optional[Union[str, float]] = None
    cache: list[dict[str, Any]] = Field(default_factory=list)


class FavoritoIn(ModalidadeRef):
    identificador: str = ""
    dezenas: list[int] = Field(default_factory=list)
    extras: dict[str, Any] = Field(default_factory=dict)
    linha: int = 0
    numeros_brutos: str = ""
    nome: str = ""


class AtualizarResultadosIn(ModalidadeRef):
    quantidade: Optional[int] = 200


class ErroOut(BaseModel):
    erro: str
