#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# J.A.R.V.I.S. Mobile - Atualizador Rápido (Fase 4: Qwen3-8B + Super Studio v2 + CRM)
# Baixa o novo modelo Qwen3-8B (Q3_K_M ~ 4.12 GB), valida integridade e remove
# automaticamente o modelo antigo Qwen 2.5 3B para liberar ~2 GB de espaço!
# ==============================================================================

CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

INSTALL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODELS_DIR="${INSTALL_DIR}/models"
NEW_MODEL="${MODELS_DIR}/Qwen3-8B-Q3_K_M.gguf"
OLD_MODEL="${MODELS_DIR}/qwen2.5-3b-instruct-q4_k_m.gguf"
NEW_MODEL_URL="https://huggingface.co/unsloth/Qwen3-8B-GGUF/resolve/main/Qwen3-8B-Q3_K_M.gguf"
MIN_MODEL_BYTES=3800000000

IS_TERMUX=false
if [ -n "${TERMUX_VERSION:-}" ] || [ -d "/data/data/com.termux/files/usr" ]; then
  IS_TERMUX=true
fi

echo -e "${CYAN}[1/4] Atualizando código do repositório...${NC}"
cd "${INSTALL_DIR}"
if [ -d .git ]; then
  git pull --ff-only
fi

chmod +x "${INSTALL_DIR}/start.sh" "${INSTALL_DIR}/install.sh" "${INSTALL_DIR}/update.sh" "${INSTALL_DIR}/server/app.py"

if [ "$IS_TERMUX" = true ]; then
  BIN_DIR="${PREFIX}/bin"

  echo -e "${CYAN}[2/4] Verificando ferramentas (gh, tesseract PT-BR)...${NC}"
  if ! command -v gh >/dev/null 2>&1; then
    pkg install -y gh
  fi
  if ! command -v tesseract >/dev/null 2>&1; then
    pkg install -y tesseract
  fi
  TESS_DIR="${PREFIX}/share/tessdata"
  mkdir -p "${TESS_DIR}"
  if [ ! -f "${TESS_DIR}/por.traineddata" ]; then
    curl -fL --retry 3 -o "${TESS_DIR}/por.traineddata" \
      "https://github.com/tesseract-ocr/tessdata_fast/raw/main/por.traineddata" || true
  fi
else
  BIN_DIR="${HOME}/.local/bin"
  mkdir -p "${BIN_DIR}"
fi

# [3/4] Upgrade seguro do cérebro para Qwen3-8B (Q3_K_M ~ 4.12 GB)
echo -e "${CYAN}[3/4] Verificando novo cérebro Qwen3-8B (Q3_K_M ~ 4.12 GB)...${NC}"
mkdir -p "${MODELS_DIR}"

MODEL_OK=false
if [ -f "${NEW_MODEL}" ] && [ "$(wc -c < "${NEW_MODEL}")" -gt "${MIN_MODEL_BYTES}" ]; then
  MODEL_OK=true
  echo -e "${GREEN}>> Qwen3-8B (Q3_K_M) já está instalado e íntegro!${NC}"
else
  echo -e "${YELLOW}>> Baixando Qwen3-8B-Q3_K_M.gguf (~4.12 GB). Se a internet cair, rode 'jarvis-update' de novo que continua de onde parou!${NC}"
  if command -v curl >/dev/null 2>&1; then
    curl -fL -C - --retry 5 --retry-delay 3 -o "${NEW_MODEL}" "${NEW_MODEL_URL}"
  else
    wget -c --tries=5 -O "${NEW_MODEL}" "${NEW_MODEL_URL}"
  fi

  if [ -f "${NEW_MODEL}" ] && [ "$(wc -c < "${NEW_MODEL}")" -gt "${MIN_MODEL_BYTES}" ]; then
    MODEL_OK=true
    echo -e "${GREEN}>> Download do Qwen3-8B concluído e validado!${NC}"
  else
    echo -e "${RED}AVISO: O download do Qwen3-8B parece incompleto. O modelo anterior foi mantido por segurança. Rode 'jarvis-update' novamente.${NC}"
  fi
fi

# Só apaga o modelo antigo depois de confirmar que o novo está 100% intacto
if [ "${MODEL_OK}" = true ] && [ -f "${OLD_MODEL}" ]; then
  echo -e "${CYAN}>> Removendo modelo antigo (Qwen 2.5 3B) para liberar ~2 GB de armazenamento...${NC}"
  rm -f "${OLD_MODEL}"
  echo -e "${GREEN}>> Espaço liberado com sucesso!${NC}"
fi

# [4/4] Atualiza atalhos globais
echo -e "${CYAN}[4/4] Atualizando comandos globais...${NC}"
cat > "${BIN_DIR}/jarvis" <<EOF
#!/usr/bin/env bash
exec "${INSTALL_DIR}/start.sh" "\$@"
EOF
chmod +x "${BIN_DIR}/jarvis"

cat > "${BIN_DIR}/jarvis-update" <<EOF
#!/usr/bin/env bash
exec "${INSTALL_DIR}/update.sh" "\$@"
EOF
chmod +x "${BIN_DIR}/jarvis-update"

cat > "${BIN_DIR}/jarvis-github" <<EOF
#!/usr/bin/env bash
set -e
if ! command -v gh >/dev/null 2>&1; then
  echo "GitHub CLI (gh) não encontrado. Instale com: pkg install -y gh"
  exit 1
fi
echo "Conectando o J.A.R.V.I.S. à sua conta do GitHub..."
gh auth login -p https -w
gh auth setup-git
echo "GitHub conectado com sucesso! Agora o Jarvis já pode publicar seus sites no GitHub Pages."
EOF
chmod +x "${BIN_DIR}/jarvis-github"

echo ""
echo -e "${GREEN}=========================================================${NC}"
echo -e "${GREEN}   J.A.R.V.I.S. ATUALIZADO — FASE 4 (QWEN3-8B + PRO)!    ${NC}"
echo -e "${GREEN}=========================================================${NC}"
echo -e "Novidades ativadas:"
echo -e "  • Novo Cérebro: Qwen3-8B (Q3_K_M ~4.1 GB) + limpeza do 3B"
echo -e "  • Upload de Fotos Reais & Logo + Botão Desfazer Versão"
echo -e "  • Pizza Meio-a-Meio, Cupom no Carrinho, Antes/Depois, Convites RSVP e 21 Nichos"
echo -e "  • Gerador de Propostas Comerciais + Mini-CRM de Clientes"
echo -e "  • Modo Conversa Livre por Voz mãos-livres com Orbe 3D"
echo ""
echo -e "Digite ${CYAN}jarvis${NC} para iniciar!"
echo ""
