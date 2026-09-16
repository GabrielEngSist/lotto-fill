"""API FastAPI + SPA React. Encerra o processo ao fechar a aba."""

from __future__ import annotations

import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from caixa_apostas.presentation.api.routes import router

WEBUI = Path(__file__).resolve().parents[2] / "webui"
INDEX = WEBUI / "index.html"


class ControleServidor:
    def __init__(self) -> None:
        self.server: uvicorn.Server | None = None
        self.inicio = time.monotonic()
        self.ultimo = 0.0
        self.viu_pagina = False
        self._lock = threading.Lock()

    def vivo(self) -> None:
        with self._lock:
            self.viu_pagina = True
            self.ultimo = time.monotonic()

    def pedir_saida(self) -> None:
        threading.Timer(2.0, self._sair_se_sumiu).start()

    def _sair_se_sumiu(self) -> None:
        with self._lock:
            if self.viu_pagina and time.monotonic() - self.ultimo < 1.8:
                return
        self.parar()

    def parar(self) -> None:
        if self.server is None:
            return
        self.server.should_exit = True

    def vigiar(self) -> None:
        while True:
            time.sleep(2)
            agora = time.monotonic()
            with self._lock:
                if not self.viu_pagina:
                    if agora - self.inicio > 120:
                        self.parar()
                        return
                    continue
                if agora - self.ultimo > 12:
                    self.parar()
                    return


controle = ControleServidor()
app = FastAPI(
    title="Lotto Fill",
    version="1.1.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    redoc_url=None,
)
app.include_router(router)


@app.get("/api/vivo")
@app.post("/api/vivo")
async def vivo() -> dict[str, bool]:
    controle.vivo()
    return {"ok": True}


@app.post("/api/sair")
async def sair() -> dict[str, bool]:
    controle.pedir_saida()
    return {"ok": True}


@app.exception_handler(RequestValidationError)
async def _validacao(_request: Request, exc: RequestValidationError) -> JSONResponse:
    msgs = [str(item.get("msg") or "inválido") for item in exc.errors()]
    return JSONResponse({"erro": "; ".join(msgs) or "dados inválidos"}, status_code=400)


@app.exception_handler(Exception)
async def _erro_interno(_request: Request, exc: Exception) -> JSONResponse:
    if isinstance(exc, StarletteHTTPException):
        raise exc
    return JSONResponse({"erro": str(exc)}, status_code=500)


_assets = WEBUI / "assets"
if _assets.is_dir():
    app.mount("/assets", StaticFiles(directory=_assets), name="assets")


@app.get("/")
def index() -> FileResponse:
    controle.vivo()
    return FileResponse(INDEX)


@app.get("/{caminho:path}")
def spa(caminho: str):
    if caminho.startswith("api/"):
        return JSONResponse({"erro": "não encontrado"}, status_code=404)
    alvo = (WEBUI / caminho).resolve()
    raiz = WEBUI.resolve()
    if alvo == raiz or raiz in alvo.parents:
        if alvo.is_file():
            return FileResponse(alvo)
    return FileResponse(INDEX)


def _porta_ocupada(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        return sock.connect_ex((host, port)) == 0


def _esperar_porta(host: str, port: int, timeout: float = 15.0) -> bool:
    fim = time.monotonic() + timeout
    while time.monotonic() < fim:
        if _porta_ocupada(host, port):
            return True
        time.sleep(0.05)
    return False


def _e_lotto_fill(host: str, port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://{host}:{port}/", timeout=2) as resp:
            corpo = resp.read(4000).decode("utf-8", "ignore")
    except (urllib.error.URLError, TimeoutError, OSError):
        return False
    return "Lotto Fill" in corpo or 'id="root"' in corpo


def _abrir_navegador(url: str) -> None:
    if sys.platform == "darwin":
        subprocess.Popen(
            ["/usr/bin/open", url],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return
    webbrowser.open(url)


def _avisar_mac(url: str) -> None:
    if sys.platform != "darwin":
        return
    subprocess.Popen(
        [
            "/usr/bin/osascript", "-e",
            f'display notification "{url}" with title "Lotto Fill" '
            'subtitle "Aberto no navegador"',
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _abrir_quando_pronto(host: str, port: int, url: str) -> None:
    if not _esperar_porta(host, port):
        print(f"O servidor não escutou em {url}")
        return
    _abrir_navegador(url)
    _avisar_mac(url)


def main(host: str = "127.0.0.1", port: int = 8765) -> None:
    if not INDEX.is_file():
        print(
            "Interface não encontrada em caixa_apostas/webui/index.html.\n"
            "Rode ./install.sh (Windows: install.bat) na pasta do projeto."
        )
        raise SystemExit(1)
    if _porta_ocupada(host, port):
        if _e_lotto_fill(host, port):
            url = f"http://{host}:{port}/"
            _abrir_navegador(url)
            _avisar_mac(url)
            print(f"Lotto Fill já estava aberto: {url}")
            return
        print(
            f"A porta {port} está ocupada por outro programa. "
            "Tentando a próxima."
        )
        port += 1
        if _porta_ocupada(host, port):
            print(
                f"A porta {port} também está ocupada. Feche o outro processo e tente de novo.")
            raise SystemExit(1)
    url = f"http://{host}:{port}/"
    config = uvicorn.Config(
        app, host=host, port=port, log_level="warning", access_log=False)
    servidor = uvicorn.Server(config)
    controle.server = servidor
    threading.Thread(target=controle.vigiar, daemon=True).start()
    threading.Thread(
        target=_abrir_quando_pronto, args=(host, port, url), daemon=True,
    ).start()
    print(f"Lotto Fill aberto em {url}")
    print("Feche a aba do navegador para encerrar o aplicativo.")
    try:
        servidor.run()
    except KeyboardInterrupt:
        pass
    print("Encerrado.")
