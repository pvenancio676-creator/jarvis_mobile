#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# J.A.R.V.I.S. Mobile - Inicializador (Fase 4: Qwen3-8B Q3_K_M + Super Studio)
# ==============================================================================

CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NEW_MODEL="${BASE_DIR}/models/Qwen3-8B-Q3_K_M.gguf"
OLD_MODEL="${BASE_DIR}/models/qwen2.5-3b-instruct-q4_k_m.gguf"

if [ -n "${JARVIS_MODEL_FILE:-}" ]; then
  MODEL_FILE="${JARVIS_MODEL_FILE}"
  MODEL_LABEL="${JARVIS_MODEL_NAME:-Qwen Local}"
elif [ -f "${NEW_MODEL}" ]; then
  MODEL_FILE="${NEW_MODEL}"
  MODEL_LABEL="Qwen 3 8B"
elif [ -f "${OLD_MODEL}" ]; then
  MODEL_FILE="${OLD_MODEL}"
  MODEL_LABEL="Qwen 2.5 3B"
else
  echo -e "${RED}ERRO: Nenhum modelo encontrado em ${BASE_DIR}/models/.${NC}"
  echo -e "Rode 'jarvis-update' ou 'bash ${BASE_DIR}/install.sh' para baixar o Qwen3-8B."
  exit 1
fi

LLM_HOST="127.0.0.1"
LLM_PORT="${JARVIS_LLM_PORT:-8081}"
WEB_PORT="${JARVIS_PORT:-8000}"
THREADS="${JARVIS_THREADS:-4}"
CTX_SIZE="${JARVIS_CTX:-4096}"
LOG_FILE="${BASE_DIR}/llama.log"

# Localiza o binário llama-server
if command -v llama-server >/dev/null 2>&1; then
  LLAMA_BIN="$(command -v llama-server)"
elif [ -x "${BASE_DIR}/llama.cpp/build/bin/llama-server" ]; then
  LLAMA_BIN="${BASE_DIR}/llama.cpp/build/bin/llama-server"
else
  echo -e "${RED}ERRO: llama-server não encontrado. Rode 'bash ${BASE_DIR}/install.sh' primeiro.${NC}"
  exit 1
fi

LLAMA_PID=""
cleanup() {
  echo ""
  echo -e "${YELLOW}[JARVIS] Desligando núcleo ${MODEL_LABEL} e liberando RAM/bateria...${NC}"
  if [ -n "${LLAMA_PID}" ] && kill -0 "${LLAMA_PID}" 2>/dev/null; then
    kill "${LLAMA_PID}" 2>/dev/null || true
    wait "${LLAMA_PID}" 2>/dev/null || true
  fi
  echo -e "${GREEN}[JARVIS] Encerrado com segurança.${NC}"
}
trap cleanup EXIT INT TERM

echo -e "${CYAN}"
echo "=================================================="
echo "          INICIANDO J.A.R.V.I.S. MOBILE           "
echo "              FASE 4 • ${MODEL_LABEL}             "
echo "=================================================="
echo -e "${NC}"

# Inicia o motor em background (4 threads e ctx 4096 para caber com folga em 4.5GB de RAM)
echo -e "${CYAN}[1/2] Carregando ${MODEL_LABEL} na memória (${THREADS} threads, ctx ${CTX_SIZE})...${NC}"
"${LLAMA_BIN}" \
  -m "${MODEL_FILE}" \
  --host "${LLM_HOST}" \
  --port "${LLM_PORT}" \
  -c "${CTX_SIZE}" \
  -t "${THREADS}" \
  --no-webui \
  > "${LOG_FILE}" 2>&1 &
LLAMA_PID=$!

# Aguarda o modelo carregar (8B pode levar até ~90s na primeira leitura do armazenamento)
READY=0
for i in $(seq 1 90); do
  if ! kill -0 "${LLAMA_PID}" 2>/dev/null; then
    echo -e "${RED}ERRO: O motor llama-server fechou inesperadamente. Veja o log:${NC}"
    tail -n 25 "${LOG_FILE}" || true
    exit 1
  fi
  if curl -sf "http://${LLM_HOST}:${LLM_PORT}/health" >/dev/null 2>&1; then
    READY=1
    break
  fi
  printf "."
  sleep 1
done
echo ""

if [ "${READY}" -eq 1 ]; then
  echo -e "${GREEN}>> Núcleo ${MODEL_LABEL} ONLINE!${NC}"
else
  echo -e "${YELLOW}>> O modelo ainda está carregando em segundo plano; abrindo interface mesmo assim...${NC}"
fi

echo -e "${CYAN}[2/2] Iniciando Interface J.A.R.V.I.S. em http://localhost:${WEB_PORT}${NC}"
echo -e "${YELLOW}>> Pressione Ctrl+C no Termux quando terminar de usar para economizar bateria.${NC}"
echo ""

if command -v termux-open-url >/dev/null 2>&1; then
  (sleep 2 && termux-open-url "http://localhost:${WEB_PORT}") >/dev/null 2>&1 &
fi

export JARVIS_PORT="${WEB_PORT}"
export JARVIS_LLM_URL="http://${LLM_HOST}:${LLM_PORT}"
export JARVIS_MODEL_NAME="${MODEL_LABEL}"

python3 "${BASE_DIR}/server/app.py"
