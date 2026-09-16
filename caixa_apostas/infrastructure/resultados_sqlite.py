"""Cache local (SQLite) dos concursos já publicados pela Caixa."""

from __future__ import annotations

import json
import os
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from caixa_apostas.domain.conferencia import ResultadoOficial, resultado_de_json, resultado_json

_LOCK = threading.RLock()
_CONEXAO: sqlite3.Connection | None = None
_CAMINHO: Path | None = None


def pasta_dados() -> Path:
    env = os.environ.get("LOTTO_FILL_DATA")
    if env:
        return Path(env)
    return Path(__file__).resolve().parents[2] / "data"


def caminho_banco() -> Path:
    if _CAMINHO is not None:
        return _CAMINHO
    return pasta_dados() / "resultados.sqlite"


def definir_caminho(caminho: Path | None) -> None:
    global _CAMINHO
    with _LOCK:
        _fechar()
        _CAMINHO = Path(caminho) if caminho else None


def resetar() -> None:
    definir_caminho(None)


def _fechar() -> None:
    global _CONEXAO
    if _CONEXAO is not None:
        _CONEXAO.close()
        _CONEXAO = None


def _conectar() -> sqlite3.Connection:
    global _CONEXAO
    if _CONEXAO is not None:
        return _CONEXAO
    destino = caminho_banco()
    destino.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(destino), check_same_thread=False)
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS resultados (
            slug TEXT NOT NULL,
            numero INTEGER NOT NULL,
            json TEXT NOT NULL,
            consultado_em TEXT NOT NULL,
            PRIMARY KEY (slug, numero)
        )
        """
    )
    con.commit()
    _CONEXAO = con
    return con


def obter(slug: str, numero: int) -> ResultadoOficial | None:
    with _LOCK:
        row = _conectar().execute(
            "SELECT json FROM resultados WHERE slug = ? AND numero = ?",
            (slug, int(numero)),
        ).fetchone()
    if not row:
        return None
    dados: dict[str, Any] = json.loads(row[0])
    res = resultado_de_json(dados)
    return res if res.encontrado and res.numero else None


def listar(slug: str) -> list[ResultadoOficial]:
    with _LOCK:
        rows = _conectar().execute(
            "SELECT json FROM resultados WHERE slug = ? ORDER BY numero DESC",
            (slug,),
        ).fetchall()
    saida: list[ResultadoOficial] = []
    for row in rows:
        dados: dict[str, Any] = json.loads(row[0])
        res = resultado_de_json(dados)
        if res.encontrado and res.numero:
            saida.append(res)
    return saida


def gravar(slug: str, resultado: ResultadoOficial) -> None:
    if not resultado.encontrado or not resultado.numero:
        return
    payload = json.dumps(resultado_json(resultado), ensure_ascii=False)
    agora = datetime.now(timezone.utc).isoformat()
    with _LOCK:
        con = _conectar()
        con.execute(
            """
            INSERT INTO resultados (slug, numero, json, consultado_em)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(slug, numero) DO UPDATE SET
                json = excluded.json,
                consultado_em = excluded.consultado_em
            """,
            (slug, int(resultado.numero), payload, agora),
        )
        con.commit()
