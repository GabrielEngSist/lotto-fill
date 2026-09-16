"""Servidor HTTP local (stdlib) — adaptação de apresentação."""

from __future__ import annotations

import json
import socket
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from caixa_apostas.domain.geracao import GeradorError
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
    modalidade_json,
)

WEBUI = Path(__file__).resolve().parents[2] / "webui"
TIPOS = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
}


class ControleServidor:
    """Encerra o processo quando a aba do navegador some."""

    def __init__(self) -> None:
        self.servidor: ThreadingHTTPServer | None = None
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
        if self.servidor is None:
            return
        threading.Thread(target=self.servidor.shutdown, daemon=True).start()

    def vigiar(self) -> None:
        while True:
            time.sleep(2)
            agora = time.monotonic()
            with self._lock:
                if not self.viu_pagina:
                    if agora - self.inicio > 45:
                        self.parar()
                        return
                    continue
                if agora - self.ultimo > 12:
                    self.parar()
                    return


controle = ControleServidor()


class LottoFillHandler(BaseHTTPRequestHandler):
    def log_message(self, formato: str, *args: Any) -> None:
        print(f"  {self.address_string()} {formato % args}")

    def _ler_corpo(self) -> bytes:
        tamanho = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(tamanho) if tamanho else b""

    def _corpo(self) -> dict[str, Any]:
        bruto = self._ler_corpo()
        if not bruto:
            return {}
        return json.loads(bruto.decode("utf-8"))

    def _json(self, codigo: int, dados: dict[str, Any] | list[Any]) -> None:
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _arquivo(self, caminho: Path) -> None:
        alvo = (WEBUI / caminho.name).resolve()
        if alvo.parent != WEBUI.resolve() or not alvo.is_file():
            self._json(404, {"erro": "não encontrado"})
            return
        dados = alvo.read_bytes()
        self.send_response(200)
        self.send_header(
            "Content-Type", TIPOS.get(alvo.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/":
            controle.vivo()
            self._arquivo(WEBUI / "index.html")
            return
        if path.startswith("/static/"):
            self._arquivo(WEBUI / Path(path).name)
            return
        if path == "/api/vivo":
            controle.vivo()
            self._json(200, {"ok": True})
            return
        if path == "/api/modalidades":
            self._json(200, api_modalidades()["dados"])
            return
        if path.startswith("/api/jobs/"):
            job_id = path.rsplit("/", 1)[-1]
            try:
                self._json(200, api_job(job_id))
            except KeyError as exc:
                self._json(404, {"erro": str(exc)})
            return
        self._json(404, {"erro": "não encontrado"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/vivo":
            self._ler_corpo()
            controle.vivo()
            self._json(200, {"ok": True})
            return
        if path == "/api/sair":
            self._ler_corpo()
            controle.pedir_saida()
            self._json(200, {"ok": True})
            return
        try:
            dados = self._corpo()
            if path == "/api/parse-csv":
                self._json(200, api_parse_csv(dados))
                return
            if path == "/api/surpresinha":
                self._json(200, api_surpresinha(dados))
                return
            if path == "/api/simular":
                self._json(200, api_simular(dados))
                return
            if path == "/api/csv":
                conteudo, nome = api_csv(dados)
                self.send_response(200)
                self.send_header("Content-Type", "text/csv; charset=utf-8")
                self.send_header(
                    "Content-Disposition", f'attachment; filename="{nome}"')
                self.send_header("Content-Length", str(len(conteudo)))
                self.end_headers()
                self.wfile.write(conteudo)
                return
            if path == "/api/resultado":
                self._json(200, api_resultado(dados))
                return
            if path == "/api/conferir":
                self._json(200, api_conferir(dados))
                return
            if path == "/api/estimar":
                self._json(200, api_estimar(dados))
                return
            if path == "/api/enviar":
                self._json(200, api_enviar(dados))
                return
            self._json(404, {"erro": "não encontrado"})
        except (ValueError, GeradorError, json.JSONDecodeError, KeyError) as exc:
            self._json(400, {"erro": str(exc)})
        except Exception as exc:
            self._json(500, {"erro": str(exc)})


def _porta_ocupada(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        return sock.connect_ex((host, port)) == 0


def main(host: str = "127.0.0.1", port: int = 8765) -> None:
    url = f"http://{host}:{port}/"
    if _porta_ocupada(host, port):
        webbrowser.open(url)
        print(f"Lotto Fill já estava aberto: {url}")
        return
    servidor = ThreadingHTTPServer((host, port), LottoFillHandler)
    controle.servidor = servidor
    threading.Thread(target=controle.vigiar, daemon=True).start()
    threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    print(f"Lotto Fill aberto em {url}")
    print("Feche a aba do navegador para encerrar o aplicativo.")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    servidor.server_close()
    print("Encerrado.")


if __name__ == "__main__":
    main()
