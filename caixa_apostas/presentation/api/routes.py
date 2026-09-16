"""Rotas HTTP: adaptam Pydantic → commands/queries já existentes."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse, Response

from caixa_apostas.domain.geracao import GeradorError
from caixa_apostas.presentation.api.schemas import (
    CarrinhoIn,
    ConferirIn,
    EstimarIn,
    ParseCsvIn,
    ResultadoIn,
    SurpresinhaIn,
)
from caixa_apostas.presentation.web.json_api import (
    api_conferir,
    api_csv,
    api_enviar,
    api_estimar,
    api_job,
    api_modalidades,
    api_parse_csv,
    api_resultado,
    api_simular,
    api_surpresinha,
)

router = APIRouter()


def _payload(modelo) -> dict:
    return modelo.model_dump(exclude_none=False)


def _erro(exc: Exception, codigo: int) -> JSONResponse:
    return JSONResponse({"erro": str(exc)}, status_code=codigo)


@router.get("/api/modalidades")
def get_modalidades():
    return api_modalidades()["dados"]


@router.post("/api/parse-csv")
def post_parse_csv(body: ParseCsvIn):
    try:
        return api_parse_csv(_payload(body))
    except ValueError as exc:
        return _erro(exc, 400)


@router.post("/api/surpresinha")
def post_surpresinha(body: SurpresinhaIn):
    try:
        return api_surpresinha(_payload(body))
    except (ValueError, GeradorError) as exc:
        return _erro(exc, 400)


@router.post("/api/simular")
def post_simular(body: CarrinhoIn):
    try:
        return api_simular(_payload(body))
    except ValueError as exc:
        return _erro(exc, 400)


@router.post("/api/csv")
def post_csv(body: CarrinhoIn):
    try:
        conteudo, nome = api_csv(_payload(body))
    except ValueError as exc:
        return _erro(exc, 400)
    return Response(
        content=conteudo,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{nome}"'},
    )


@router.post("/api/resultado")
def post_resultado(body: ResultadoIn):
    try:
        return api_resultado(_payload(body))
    except ValueError as exc:
        return _erro(exc, 400)


@router.post("/api/conferir")
def post_conferir(body: ConferirIn):
    try:
        return api_conferir(_payload(body))
    except ValueError as exc:
        return _erro(exc, 400)


@router.post("/api/estimar")
def post_estimar(body: EstimarIn):
    try:
        return api_estimar(_payload(body))
    except ValueError as exc:
        return _erro(exc, 400)


@router.post("/api/enviar")
def post_enviar(body: CarrinhoIn):
    try:
        return api_enviar(_payload(body))
    except ValueError as exc:
        return _erro(exc, 400)


@router.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    try:
        return api_job(job_id)
    except KeyError as exc:
        return JSONResponse({"erro": str(exc)}, status_code=404)
