"""Fila de jobs de envio em memória."""

from __future__ import annotations

import threading
import uuid
from typing import Any


class JobFilaMemoria:
    def __init__(self) -> None:
        self._jobs: dict[str, dict[str, Any]] = {}
        self._lock = threading.Lock()

    def criar(self) -> str:
        job_id = uuid.uuid4().hex[:12]
        with self._lock:
            self._jobs[job_id] = {
                "done": False, "logs": [], "ok": 0, "falhas": 0, "erro": None,
            }
        return job_id

    def obter(self, job_id: str) -> dict[str, Any] | None:
        with self._lock:
            job = self._jobs.get(job_id)
            return dict(job) if job else None

    def log(self, job_id: str, msg: str) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is not None:
                job["logs"].append(msg)

    def concluir(
        self,
        job_id: str,
        *,
        ok: int = 0,
        falhas: int = 0,
        erro: str | None = None,
    ) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return
            if erro:
                job["erro"] = erro
            else:
                job["ok"] = ok
                job["falhas"] = falhas
            job["done"] = True
