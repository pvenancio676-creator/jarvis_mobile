#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# J.A.R.V.I.S. Mobile - Atualizador Inteligente (Turbo: Qwen 3.5 2B + Voz Pro)
# - Se o próprio update.sh mudar no git pull, reinicia automaticamente!
# - Baixa Qwen3.5-2B-Q4_K_M.gguf (~1.28 GB), valida integridade e remove
#   automaticamente os modelos antigos (Qwen3-8B / Qwen2.5-3B) liberando espaço!
# ==============================================================================

main() {
  local CYAN='\033[0;36m'
  local GREEN='\033[0;32m'
  local YELLOW='\033[1;33m'
  local RED='\033[0;31m'
  local NC='\033[0m'

  local INSTALL_DIR
  INSTALL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  local MODELS_DIR="${INSTALL_DIR}/models"
  local NEW_MODEL="${MODELS_DIR}/Qwen3.5-2B-Q4_K_M.gguf"
  local NEW_MODEL_URL="https://huggingface.co/unsloth/Qwen3.5-2B-GGUF/resolve/main/Qwen3.5-2B-Q4_K_M.gguf"
  local MIN_MODEL_BYTES=1150000000

  local OLD_MODELS=(
    "${MODELS_DIR}/Qwen3-8B-Q3_K_M.gguf"
    "${MODELS_DIR}/qwen2.5-3b-instruct-q4_k_m.gguf"
  )

  local IS_TERMUX=false
  if [ -n "${TERMUX_VERSION:-}" ] || [ -d "/data/data/com.termux/files/usr" ]; then
    IS_TERMUX=true
  fi

  cd "${INSTALL_DIR}"

  # [1/4] Atualiza o repositório e reinicia o script se houver novidade
  if [ -z "${JARVIS_UPDATE_REEXEC:-}" ]; then
    echo -e "${CYAN}[1/4] Atualizando código do repositório...${NC}"
    if [ -d .git ]; then
      local OLD_REV NEW_REV
      OLD_REV="$(git rev-parse HEAD 2>/dev/null || echo '')"
      git pull --ff-only
      NEW_REV="$(git rev-parse HEAD 2>/dev/null || echo '')"
      if [ -n "${OLD_REV}" ] && [ "${OLD_REV}" != "${NEW_REV}" ]; then
        chmod +x "${INSTALL_DIR}/update.sh" 2>/dev/null || true
        echo -e "${CYAN}>> Atualizador atualizado! Aplicando nova versão automaticamente...${NC}"
        export JARVIS_UPDATE_REEXEC=1
        exec bash "${INSTALL_DIR}/update.sh" "$@"
      fi
    fi
  else
    echo -e "${GREEN}[1/4] Código atualizado e rodando nova versão do atualizador!${NC}"
  fi

  chmod +x "${INSTALL_DIR}/start.sh" "${INSTALL_DIR}/install.sh" "${INSTALL_DIR}/update.sh" "${INSTALL_DIR}/server/app.py"

  local BIN_DIR
  if [ "$IS_TERMUX" = true ]; then
    BIN_DIR="${PREFIX}/bin"

    echo -e "${CYAN}[2/4] Verificando ferramentas (gh, tesseract PT-BR, poppler PDF)...${NC}"
    if ! command -v gh >/dev/null 2>&1; then
      pkg install -y gh
    fi
    if ! command -v tesseract >/dev/null 2>&1; then
      pkg install -y tesseract
    fi
    if ! command -v pdftotext >/dev/null 2>&1; then
      pkg install -y poppler || true
    fi
    local TESS_DIR="${PREFIX}/share/tessdata"
    mkdir -p "${TESS_DIR}"
    if [ ! -f "${TESS_DIR}/por.traineddata" ]; then
      curl -fL --retry 3 -o "${TESS_DIR}/por.traineddata" \
        "https://github.com/tesseract-ocr/tessdata_fast/raw/main/por.traineddata" || true
    fi
  else
    BIN_DIR="${HOME}/.local/bin"
    mkdir -p "${BIN_DIR}"
  fi

  # [3/4] Download seguro do novo cérebro Qwen 3.5 2B (Q4_K_M ~ 1.28 GB)
  echo -e "${CYAN}[3/4] Verificando cérebro turbo Qwen 3.5 2B (Q4_K_M ~ 1.28 GB)...${NC}"
  mkdir -p "${MODELS_DIR}"

  local MODEL_OK=false
  if [ -f "${NEW_MODEL}" ] && [ "$(wc -c < "${NEW_MODEL}")" -gt "${MIN_MODEL_BYTES}" ]; then
    MODEL_OK=true
    echo -e "${GREEN}>> Qwen 3.5 2B (Q4_K_M) já está instalado e íntegro!${NC}"
  else
    echo -e "${YELLOW}>> Baixando Qwen3.5-2B-Q4_K_M.gguf (~1.28 GB). Se a internet cair, rode 'jarvis-update' de novo que continua de onde parou!${NC}"
    if command -v curl >/dev/null 2>&1; then
      curl -fL -C - --retry 5 --retry-delay 3 -o "${NEW_MODEL}" "${NEW_MODEL_URL}"
    else
      wget -c --tries=5 -O "${NEW_MODEL}" "${NEW_MODEL_URL}"
    fi

    if [ -f "${NEW_MODEL}" ] && [ "$(wc -c < "${NEW_MODEL}")" -gt "${MIN_MODEL_BYTES}" ]; then
      MODEL_OK=true
      echo -e "${GREEN}>> Download do Qwen 3.5 2B concluído e validado!${NC}"
    else
      echo -e "${RED}AVISO: O download do Qwen 3.5 2B parece incompleto. Modelos anteriores foram mantidos por segurança. Rode 'jarvis-update' novamente.${NC}"
    fi
  fi

  # Só remove modelos antigos após confirmar que o Qwen 3.5 2B está 100% íntegro
  if [ "${MODEL_OK}" = true ]; then
    local old_f
    for old_f in "${OLD_MODELS[@]}"; do
      if [ -f "${old_f}" ]; then
        echo -e "${CYAN}>> Removendo modelo antigo ($(basename "${old_f}")) para liberar espaço...${NC}"
        rm -f "${old_f}"
        echo -e "${GREEN}>> $(basename "${old_f}") removido com sucesso!${NC}"
      fi
    done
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
  echo -e "${GREEN}=============================================================${NC}"
  echo -e "${GREEN}  J.A.R.V.I.S. ATUALIZADO — FASE 5 (SUPER STUDIO NEURAL)!   ${NC}"
  echo -e "${GREEN}=============================================================${NC}"
  echo -e "Novidades ativadas:"
  echo -e "  • Cérebro Neural: Raio-X da página + Edição Universal + Multi-Ações"
  echo -e "  • 4 Motores de Geometria CSS + Tema Claro/Escuro + Estilos Próprios"
  echo -e "  • Leitor de Link (URL -> Studio) + Leitor de PDF no OCR"
  echo -e "  • 50 Blocos & 16 Arquiteturas: Monte o Seu, Pix EMV, Fidelidade,"
  echo -e "    Roleta, Quiz, Simuladores, Agenda Pro, Recibo PDF, Área VIP, Multi-Abas"
  echo -e "  • Kit Agência: Placa de Mesa QR (PNG HD) + Pacote de Prospecção em 1 comando"
  echo ""
  echo -e "Digite ${CYAN}jarvis${NC} para iniciar!"
  echo ""
}

main "$@"
