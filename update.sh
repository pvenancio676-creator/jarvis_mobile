#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# J.A.R.V.I.S. Mobile - Atualizador Rápido (Fase 3 - Super Studio + OCR PT-BR)
# Não baixa o modelo Qwen novamente!
# ==============================================================================

CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

INSTALL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IS_TERMUX=false
if [ -n "${TERMUX_VERSION:-}" ] || [ -d "/data/data/com.termux/files/usr" ]; then
  IS_TERMUX=true
fi

echo -e "${CYAN}[JARVIS] Atualizando código do repositório...${NC}"
cd "${INSTALL_DIR}"
if [ -d .git ]; then
  git pull --ff-only
fi

chmod +x "${INSTALL_DIR}/start.sh" "${INSTALL_DIR}/install.sh" "${INSTALL_DIR}/update.sh" "${INSTALL_DIR}/server/app.py"

if [ "$IS_TERMUX" = true ]; then
  BIN_DIR="${PREFIX}/bin"

  if ! command -v gh >/dev/null 2>&1; then
    echo -e "${CYAN}[JARVIS] Instalando GitHub CLI (gh)...${NC}"
    pkg install -y gh
  fi

  if ! command -v tesseract >/dev/null 2>&1; then
    echo -e "${CYAN}[JARVIS] Instalando Tesseract OCR para leitura de prints de cardápios...${NC}"
    pkg install -y tesseract
  fi

  TESS_DIR="${PREFIX}/share/tessdata"
  mkdir -p "${TESS_DIR}"
  if [ ! -f "${TESS_DIR}/por.traineddata" ]; then
    echo -e "${CYAN}[JARVIS] Baixando idioma Português (PT-BR) para o leitor OCR (~4 MB)...${NC}"
    curl -fL --retry 3 -o "${TESS_DIR}/por.traineddata" \
      "https://github.com/tesseract-ocr/tessdata_fast/raw/main/por.traineddata" || \
      echo -e "${YELLOW}>> Aviso: não foi possível baixar por.traineddata agora; OCR usará idioma padrão.${NC}"
  fi
else
  BIN_DIR="${HOME}/.local/bin"
  mkdir -p "${BIN_DIR}"
fi

# Garante os 3 comandos globais atualizados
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
echo -e "${GREEN}======================================================${NC}"
echo -e "${GREEN}  J.A.R.V.I.S. ATUALIZADO — FASE 3 (SUPER STUDIO)!    ${NC}"
echo -e "${GREEN}======================================================${NC}"
echo -e "Novidades ativadas:"
echo -e "  • Orbe 3D Holográfico com animações suaves"
echo -e "  • Super Studio Multi-Skill (35+ blocos, 10 backgrounds, 14 nichos)"
echo -e "  • Leitor de prints de cardápios (OCR PT-BR offline)"
echo -e "  • Preview Celular / Tablet / PC + Link Personalizado + QR Code + ZIP"
echo ""
echo -e "Digite ${CYAN}jarvis${NC} para iniciar!"
echo ""
