#!/usr/bin/env bash
set -u

ROOT="$(cd "$(dirname "$0")" && pwd)"
BACKEND_PID=""
FRONTEND_PID=""
TAIL_BACKEND=""
LOG_DIR=""

cleanup() {
    trap - INT TERM EXIT
    echo "[info] Encerrando serviços iniciados pelo script..."
    for pid in "$BACKEND_PID" "$FRONTEND_PID" "$TAIL_BACKEND"; do
        if [ -n "$pid" ]; then kill "$pid" 2>/dev/null || true; fi
    done
    for pid in "$BACKEND_PID" "$FRONTEND_PID" "$TAIL_BACKEND"; do
        if [ -n "$pid" ]; then wait "$pid" 2>/dev/null || true; fi
    done
    if [ -n "$LOG_DIR" ]; then
        rm -f "$LOG_DIR/backend.log" "$LOG_DIR/frontend.log"
        rmdir "$LOG_DIR" 2>/dev/null || true
    fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

for cmd in uv curl python3 lsof; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "[erro] Dependência necessária não encontrada: $cmd" >&2
        exit 1
    fi
done
for file in backend/main.py backend/pyproject.toml backend/uv.lock frontend/app.py frontend/pyproject.toml frontend/uv.lock scripts/verificar_ambiente.py; do
    if [ ! -f "$ROOT/$file" ]; then echo "[erro] Arquivo ausente: $file" >&2; exit 1; fi
done

echo '[1/5] Verificando portas 8000 e 5001...'
for port in 8000 5001; do
    if lsof -nP -iTCP:"$port" -sTCP:LISTEN; then
        echo "[erro] Porta $port ocupada. Encerre o serviço correspondente e tente novamente." >&2
        exit 1
    fi
done
# A tentativa de bind também detecta conflitos que não aparecem no lsof.
if ! python3 -c 'import socket
for host, port in (("0.0.0.0", 8000), ("127.0.0.1", 5001)):
    with socket.socket() as s:
        s.bind((host, port))' ; then
    echo '[erro] Não foi possível reservar uma das portas necessárias.' >&2
    exit 1
fi

echo '[2/5] Sincronizando dependências do backend...'
if ! (cd "$ROOT/backend" && uv sync --locked); then echo '[erro] Falha nas dependências do backend.' >&2; exit 1; fi
echo '[2/5] Sincronizando dependências do frontend...'
if ! (cd "$ROOT/frontend" && uv sync --locked); then echo '[erro] Falha nas dependências do frontend.' >&2; exit 1; fi

echo '[3/5] Verificando configuração e banco de dados...'
if ! (cd "$ROOT/backend" && .venv/bin/python "$ROOT/scripts/verificar_ambiente.py" backend); then exit 1; fi
if ! (cd "$ROOT/frontend" && .venv/bin/python "$ROOT/scripts/verificar_ambiente.py" frontend); then exit 1; fi

LOG_DIR="$(mktemp -d "${TMPDIR:-/tmp}/paper-analyzer.XXXXXXXX")" || exit 1
touch "$LOG_DIR/backend.log" "$LOG_DIR/frontend.log"
echo '[4/5] Iniciando backend...'
(cd "$ROOT/backend" && exec env PYTHONUNBUFFERED=1 .venv/bin/python main.py) >"$LOG_DIR/backend.log" 2>&1 &
BACKEND_PID=$!
tail -f "$LOG_DIR/backend.log" "$LOG_DIR/frontend.log" &
TAIL_BACKEND=$!

wait_http() {
    pid=$1
    url=$2
    for attempt in $(seq 1 30); do
        if ! kill -0 "$pid" 2>/dev/null; then return 1; fi
        code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 1 "$url" || true)
        case "$code" in 200|301|302|303|307|308) return 0 ;; esac
        sleep 1
    done
    return 1
}
if ! wait_http "$BACKEND_PID" http://127.0.0.1:8000/; then
    echo '[erro] O backend não respondeu durante a inicialização:' >&2
    cat "$LOG_DIR/backend.log" >&2
    exit 1
fi
echo '[ok] Backend disponível em http://127.0.0.1:8000/docs'
echo '[5/5] Iniciando frontend...'
(cd "$ROOT/frontend" && exec env PYTHONUNBUFFERED=1 .venv/bin/python -m flask --app app run --no-reload --port 5001) >"$LOG_DIR/frontend.log" 2>&1 &
FRONTEND_PID=$!
if ! wait_http "$FRONTEND_PID" http://127.0.0.1:5001/; then
    echo '[erro] O frontend não respondeu durante a inicialização:' >&2
    cat "$LOG_DIR/frontend.log" >&2
    exit 1
fi
echo '[ok] Aplicação pronta: http://127.0.0.1:5001'
echo '[info] Pressione Ctrl+C para encerrar os dois serviços.'
while kill -0 "$BACKEND_PID" 2>/dev/null && kill -0 "$FRONTEND_PID" 2>/dev/null; do sleep 1; done
echo '[erro] Um dos serviços foi encerrado inesperadamente.' >&2
exit 1
