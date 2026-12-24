#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# J.A.R.V.I.S. Mobile - Inicializador Turbo (Qwen 3.5 2B + Super Studio v2)
# Otimizado para CPU ARM64 (Poco M6 Pro) com prompt caching e modo resposta direta
# ==============================================================================

CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TURBO_MODEL="${BASE_DIR}/models/Qwen3.5-2B-Q4_K_M.gguf"
PREV_MODEL="${BASE_DIR}/models/Qwen3-8B-Q3_K_M.gguf"
LEGACY_MODEL="${BASE_DIR}/models/qwen2.5-3b-instruct-q4_k_m.gguf"

if [ -n "${JARVIS_MODEL_FILE:-}" ]; then
  MODEL_FILE="${JARVIS_MODEL_FILE}"
  MODEL_LABEL="${JARVIS_MODEL_NAME:-Qwen Local}"
elif [ -f "${TURBO_MODEL}" ]; then
  MODEL_FILE="${TURBO_MODEL}"
  MODEL_LABEL="Qwen 3.5 2B"
elif [ -f "${PREV_MODEL}" ]; then
  MODEL_FILE="${PREV_MODEL}"
  MODEL_LABEL="Qwen 3 8B"
elif [ -f "${LEGACY_MODEL}" ]; then
  MODEL_FILE="${LEGACY_MODEL}"
  MODEL_LABEL="Qwen 2.5 3B"
else
  echo -e "${RED}ERRO: Nenhum modelo encontrado em ${BASE_DIR}/models/.${NC}"
  echo -e "Rode 'jarvis-update' ou 'bash ${BASE_DIR}/install.sh' para baixar o Qwen 3.5 2B."
  exit 1
fi

LLM_HOST="127.0.0.1"
LLM_PORT="${JARVIS_LLM_PORT:-8081}"
WEB_PORT="${JARVIS_PORT:-8000}"
THREADS="${JARVIS_THREADS:-4}"
BATCH_THREADS="${JARVIS_BATCH_THREADS:-6}"
CTX_SIZE="${JARVIS_CTX:-3072}"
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

# Detecta flags de aceleração suportadas pelo llama-server instalado (100% seguro contra versão)
LLAMA_HELP="$("${LLAMA_BIN}" --help 2>&1 || true)"
EXTRA_ARGS=()

if echo "${LLAMA_HELP}" | grep -q -- '--threads-batch'; then
  EXTRA_ARGS+=(-tb "${BATCH_THREADS}")
fi
if echo "${LLAMA_HELP}" | grep -q -- '--parallel'; then
  EXTRA_ARGS+=(-np 1)
fi
if echo "${LLAMA_HELP}" | grep -q -- '--no-webui'; then
  EXTRA_ARGS+=(--no-webui)
fi
if echo "${LLAMA_HELP}" | grep -q -- '--chat-template-kwargs'; then
  EXTRA_ARGS+=(--chat-template-kwargs '{"enable_thinking":false}')
fi
if echo "${LLAMA_HELP}" | grep -q -- '--reasoning-budget'; then
  EXTRA_ARGS+=(--reasoning-budget 0)
fi

echo -e "${CYAN}"
echo "=================================================="
echo "          INICIANDO J.A.R.V.I.S. MOBILE           "
echo "           MODO TURBO • ${MODEL_LABEL}            "
echo "=================================================="
echo -e "${NC}"

# Inicia o motor em background (4 threads geração, 6 threads prefill, slot único p/ cache máximo)
echo -e "${CYAN}[1/2] Carregando ${MODEL_LABEL} na memória (t=${THREADS}, tb=${BATCH_THREADS}, ctx=${CTX_SIZE})...${NC}"
"${LLAMA_BIN}" \
  -m "${MODEL_FILE}" \
  --host "${LLM_HOST}" \
  --port "${LLM_PORT}" \
  -c "${CTX_SIZE}" \
  -t "${THREADS}" \
  "${EXTRA_ARGS[@]}" \
  > "${LOG_FILE}" 2>&1 &
LLAMA_PID=$!

# Aguarda o modelo ficar pronto (Qwen 3.5 2B carrega em poucos segundos)
READY=0
for _ in $(seq 1 60); do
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
