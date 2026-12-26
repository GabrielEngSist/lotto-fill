"""Usa a aba já logada do Google Chrome, sem copiar cookies nem abrir Chromium."""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable

DOMINIO_ABA = "loteriasonline.caixa.gov.br"
APP_CHROME = Path("/Applications/Google Chrome.app")
JS_DESLIGADO = (
    "JavaScript through AppleScript is turned off",
    "Allow JavaScript from Apple Events",
    "javascript de eventos da apple",
)
MSG_LIGAR_JS = (
    "A conta já está no Chrome, mas o sistema bloqueou a leitura dos cookies. "
    "No Chrome, abra View > Developer > Allow JavaScript from Apple Events "
    "(Visualizar > Desenvolvedor > Permitir JavaScript de Eventos da Apple) "
    "e envie de novo. A sessão que já está logada será reaproveitada."
)


class ChromeAoVivoIndisponivel(RuntimeError):
    """Chrome não está instalado ou o AppleScript não conseguiu falar com ele."""


def chrome_instalado() -> bool:
    return sys.platform == "darwin" and APP_CHROME.is_dir()


def _osascript(script: str, *args: str, timeout: float = 30) -> str:
    try:
        proc = subprocess.run(
            ["/usr/bin/osascript", "-e", script, *args],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ChromeAoVivoIndisponivel(
            f"não consegui falar com o Google Chrome: {exc}"
        ) from exc
    if proc.returncode != 0:
        erro = (proc.stderr or proc.stdout or "erro no AppleScript").strip()
        raise ChromeAoVivoIndisponivel(erro)
    return (proc.stdout or "").rstrip("\n")


def chrome_em_execucao() -> bool:
    if not chrome_instalado():
        return False
    proc = subprocess.run(
        ["pgrep", "-x", "Google Chrome"],
        capture_output=True,
        text=True,
    )
    return proc.returncode == 0


def abrir_chrome(url: str) -> None:
    if not chrome_instalado():
        raise ChromeAoVivoIndisponivel("Google Chrome não está instalado.")
    subprocess.run(
        ["open", "-a", "Google Chrome", url],
        check=False,
        capture_output=True,
        text=True,
    )
    prazo = time.time() + 20
    while time.time() < prazo:
        if chrome_em_execucao():
            return
        time.sleep(0.25)
    raise ChromeAoVivoIndisponivel("o Google Chrome não abriu a tempo.")


def _js_desligado(mensagem: str) -> bool:
    texto = (mensagem or "").lower()
    return any(trecho.lower() in texto for trecho in JS_DESLIGADO)


def javascript_apple_events_ligado() -> bool:
    try:
        _executar_js_aba_ativa("1+1")
        return True
    except ChromeAoVivoIndisponivel as exc:
        if _js_desligado(str(exc)):
            return False
        raise


def _executar_js_aba_ativa(js: str) -> str:
    script = """
on run argv
  set js to item 1 of argv
  tell application "Google Chrome"
    if (count of windows) is 0 then error "Chrome sem janela"
    return execute active tab of front window javascript js
  end tell
end run
"""
    return _osascript(script, js)


def localizar_aba_caixa() -> tuple[int, int] | None:
    script = """
on run argv
  set alvo to item 1 of argv
  tell application "Google Chrome"
    set wi to 0
    repeat with w in windows
      set wi to wi + 1
      set ti to 0
      repeat with t in tabs of w
        set ti to ti + 1
        try
          if URL of t contains alvo then return (wi as text) & "," & (ti as text)
        end try
      end repeat
    end repeat
  end tell
  return ""
end run
"""
    bruto = _osascript(script, DOMINIO_ABA)
    if not bruto or "," not in bruto:
        return None
    janela, aba = bruto.split(",", 1)
    return int(janela), int(aba)


def ativar_aba(janela: int, aba: int) -> None:
    script = """
on run argv
  set wi to (item 1 of argv) as integer
  set ti to (item 2 of argv) as integer
  tell application "Google Chrome"
    set index of window wi to 1
    set active tab index of window wi to ti
    activate
  end tell
end run
"""
    _osascript(script, str(janela), str(aba))


def url_da_aba(janela: int, aba: int) -> str:
    script = """
on run argv
  set wi to (item 1 of argv) as integer
  set ti to (item 2 of argv) as integer
  tell application "Google Chrome"
    return URL of tab ti of window wi
  end tell
end run
"""
    return _osascript(script, str(janela), str(aba))


def aba_carregando(janela: int, aba: int) -> bool:
    script = """
on run argv
  set wi to (item 1 of argv) as integer
  set ti to (item 2 of argv) as integer
  tell application "Google Chrome"
    return loading of tab ti of window wi
  end tell
end run
"""
    try:
        return _osascript(script, str(janela), str(aba)).strip().lower() == "true"
    except ChromeAoVivoIndisponivel:
        return False


def definir_url(janela: int, aba: int, url: str) -> None:
    script = """
on run argv
  set wi to (item 1 of argv) as integer
  set ti to (item 2 of argv) as integer
  set destino to item 3 of argv
  tell application "Google Chrome"
    set URL of tab ti of window wi to destino
  end tell
end run
"""
    _osascript(script, str(janela), str(aba), url)


def executar_js(janela: int, aba: int, js: str) -> str:
    script = """
on run argv
  set wi to (item 1 of argv) as integer
  set ti to (item 2 of argv) as integer
  set js to item 3 of argv
  tell application "Google Chrome"
    return execute tab ti of window wi javascript js
  end tell
end run
"""
    try:
        return _osascript(script, str(janela), str(aba), js, timeout=45)
    except ChromeAoVivoIndisponivel as exc:
        if _js_desligado(str(exc)):
            raise RuntimeError(MSG_LIGAR_JS) from exc
        raise


def garantir_aba_caixa(url: str) -> tuple[int, int]:
    if not chrome_instalado():
        raise ChromeAoVivoIndisponivel("Google Chrome não está instalado.")
    if not chrome_em_execucao():
        abrir_chrome(url)
        time.sleep(1.2)
    aba = localizar_aba_caixa()
    if aba is None:
        script = """
on run argv
  set destino to item 1 of argv
  tell application "Google Chrome"
    if (count of windows) is 0 then make new window
    tell front window to make new tab with properties {URL:destino}
    activate
  end tell
end run
"""
        _osascript(script, url)
        time.sleep(1.0)
        aba = localizar_aba_caixa()
    if aba is None:
        raise ChromeAoVivoIndisponivel(
            "não achei a aba do Loterias Online no Chrome."
        )
    ativar_aba(*aba)
    return aba


def _envolver_evaluate(expressao: str, arg: Any, tem_arg: bool) -> str:
    chamada = "__fn(__arg)" if tem_arg else "__fn()"
    arg_js = json.dumps(arg, ensure_ascii=False) if tem_arg else "null"
    return (
        "(function(){\n"
        f"  const __fn = ({expressao});\n"
        f"  const __arg = {arg_js};\n"
        f"  const __res = {chamada};\n"
        "  return JSON.stringify(__res === undefined ? null : __res);\n"
        "})()"
    )


_SEM_ARG = object()


def _parse_resultado(bruto: str) -> Any:
    texto = (bruto or "").strip()
    if texto == "":
        return None
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        if texto in {"true", "false"}:
            return texto == "true"
        if texto.isdigit() or (texto.startswith("-") and texto[1:].isdigit()):
            return int(texto)
        return texto


class _LocatorChrome:
    def __init__(self, pagina: "PaginaChrome", seletor: str) -> None:
        self._pagina = pagina
        self._seletor = seletor
        self.first = self

    def count(self) -> int:
        return int(
            self._pagina.evaluate(
                "(sel) => document.querySelectorAll(sel).length",
                self._seletor,
            )
            or 0
        )

    def is_visible(self) -> bool:
        return bool(
            self._pagina.evaluate(
                """(sel) => {
                  const el = document.querySelector(sel);
                  if (!el) return false;
                  const st = window.getComputedStyle(el);
                  if (st.display === "none" || st.visibility === "hidden") return false;
                  return el.getClientRects().length > 0;
                }""",
                self._seletor,
            )
        )

    def wait_for(self, state: str = "visible", timeout: int = 2500) -> None:
        prazo = time.time() + (timeout / 1000)
        while time.time() < prazo:
            if state == "visible" and self.is_visible():
                return
            if state != "visible" and self.count() > 0:
                return
            time.sleep(0.1)
        raise TimeoutError(f"seletor {self._seletor} não ficou {state}")

    def scroll_into_view_if_needed(self) -> None:
        self._pagina.evaluate(
            """(sel) => {
              const el = document.querySelector(sel);
              if (el) el.scrollIntoView({block: "center", inline: "nearest"});
            }""",
            self._seletor,
        )

    def click(self) -> None:
        ok = self._pagina.evaluate(
            """(sel) => {
              const el = document.querySelector(sel);
              if (!el) return false;
              el.click();
              return true;
            }""",
            self._seletor,
        )
        if not ok:
            raise RuntimeError(f"não cliquei em {self._seletor}")


class PaginaChrome:
    """Subset da API do Playwright usado pelo preenchimento da Caixa."""

    def __init__(
        self,
        janela: int,
        aba: int,
        *,
        timeout_ms: int = 25_000,
        executar: Callable[[int, int, str], str] | None = None,
    ) -> None:
        self.janela = janela
        self.aba = aba
        self._timeout_ms = timeout_ms
        self._executar = executar or executar_js

    def set_default_timeout(self, timeout_ms: int) -> None:
        self._timeout_ms = timeout_ms

    def _sincronizar_aba(self) -> None:
        atual = localizar_aba_caixa()
        if atual:
            self.janela, self.aba = atual

    def goto(self, url: str, wait_until: str = "domcontentloaded") -> None:
        del wait_until
        self._sincronizar_aba()
        definir_url(self.janela, self.aba, url)
        self._esperar_carga()

    def reload(self, wait_until: str = "domcontentloaded") -> None:
        del wait_until
        self.evaluate("() => { location.reload(); return true; }")
        time.sleep(0.4)
        self._esperar_carga()

    def _esperar_carga(self) -> None:
        prazo = time.time() + max(2.0, self._timeout_ms / 1000)
        time.sleep(0.2)
        while time.time() < prazo:
            self._sincronizar_aba()
            if not aba_carregando(self.janela, self.aba):
                return
            time.sleep(0.15)

    def wait_for_timeout(self, ms: int) -> None:
        time.sleep(max(0, ms) / 1000)

    def bring_to_front(self) -> None:
        self._sincronizar_aba()
        ativar_aba(self.janela, self.aba)

    def evaluate(self, expressao: str, arg: Any = _SEM_ARG) -> Any:
        self._sincronizar_aba()
        js = _envolver_evaluate(expressao, None if arg is _SEM_ARG else arg, arg is not _SEM_ARG)
        bruto = self._executar(self.janela, self.aba, js)
        return _parse_resultado(bruto)

    def wait_for_function(self, expressao: str, timeout: int | None = None) -> Any:
        prazo = time.time() + ((timeout or self._timeout_ms) / 1000)
        ultimo = None
        while time.time() < prazo:
            ultimo = self.evaluate(expressao)
            if ultimo:
                return ultimo
            time.sleep(0.2)
        raise TimeoutError("a condição da página não apareceu a tempo")

    def locator(self, seletor: str) -> _LocatorChrome:
        return _LocatorChrome(self, seletor)

    def screenshot(self, path: str, full_page: bool = True) -> None:
        del path, full_page
        raise RuntimeError("captura de tela indisponível na sessão ao vivo do Chrome")


def conectar_pagina_caixa(url: str, timeout_ms: int = 25_000) -> PaginaChrome:
    janela, aba = garantir_aba_caixa(url)
    if not javascript_apple_events_ligado():
        raise RuntimeError(MSG_LIGAR_JS)
    pagina = PaginaChrome(janela, aba, timeout_ms=timeout_ms)
    if DOMINIO_ABA not in url_da_aba(janela, aba):
        pagina.goto(url)
    return pagina
