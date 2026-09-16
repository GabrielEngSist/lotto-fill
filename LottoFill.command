#!/bin/bash
# Dois cliques: abre o Lotto Fill no navegador e encerra ao fechar a aba.
cd "$(dirname "$0")" || exit 1
export PYTHONPATH="$(pwd)${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONNOUSERSITE=1
export PYTHONUNBUFFERED=1
if [ ! -x .venv/bin/python ]; then
  echo "Erro: ambiente .venv não encontrado. Rode ./install.sh nesta pasta." >&2
  exit 1
fi
if [ "$(sysctl -n sysctl.proc_translated 2>/dev/null)" = "1" ]; then
  exec /usr/bin/arch -arm64 /bin/bash "$0" "$@"
fi
exec .venv/bin/python apostas_web.py
