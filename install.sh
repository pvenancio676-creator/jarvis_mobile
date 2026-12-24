#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# J.A.R.V.I.S. Mobile - Instalador Automático (Fase 1)
# Otimizado para Android + Termux (ARM64) | Poco M6 Pro (12GB RAM)
# ==============================================================================

CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

INSTALL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODELS_DIR="${INSTALL_DIR}/models"
MODEL_FILE="${MODELS_DIR}/qwen2.5-3b-instruct-q4_k_m.gguf"
MODEL_URL="https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/main/qwen2.5-3b-instruct-q4_k_m.gguf"

IS_TERMUX=false
if [ -n "${TERMUX_VERSION:-}" ] || [ -d "/data/data/com.termux/files/usr" ]; then
  IS_TERMUX=true
fi

echo -e "${CYAN}"
echo "=================================================="
echo "        J.A.R.V.I.S. MOBILE - INSTALADOR          "
echo "     Fase 1: Qwen 2.5 3B + Interface Animada      "
echo "=================================================="
echo -e "${NC}"

# 1. Permissão de armazenamento no Android (para /sdcard/JarvisProjetos)
if [ "$IS_TERMUX" = true ]; then
  echo -e "${CYAN}[1/5] Configurando armazenamento e pasta de projetos...${NC}"
  if [ ! -d "${HOME}/storage/shared" ]; then
    echo -e "${YELLOW}>> O Android vai pedir permissão de armazenamento. Clique em PERMITIR.${NC}"
    termux-setup-storage || true
    sleep 2
  fi
  mkdir -p /sdcard/JarvisProjetos 2>/dev/null || true
  if [ -d "/sdcard/JarvisProjetos" ] && [ -d "${INSTALL_DIR}/projects/demo-preview" ]; then
    if [ ! -d "/sdcard/JarvisProjetos/demo-preview" ]; then
      cp -r "${INSTALL_DIR}/projects/demo-preview" "/sdcard/JarvisProjetos/" 2>/dev/null || true
    fi
  fi
else
  echo -e "${CYAN}[1/5] Ambiente Linux detectado (fora do Termux)...${NC}"
fi

# 2. Pacotes base
echo -e "${CYAN}[2/5] Atualizando sistema e instalando dependências base...${NC}"
if [ "$IS_TERMUX" = true ]; then
  pkg update -y
  DEBIAN_FRONTEND=noninteractive pkg upgrade -y -o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold"
  pkg install -y git python curl wget
else
  echo -e "${YELLOW}>> Certifique-se de ter git, python3, curl, cmake e g++/clang instalados.${NC}"
fi

# 3. Instalar ou compilar llama-server (motor de IA local)
echo -e "${CYAN}[3/5] Instalando motor de IA local (llama.cpp)...${NC}"
LLAMA_BIN=""

if command -v llama-server >/dev/null 2>&1; then
  LLAMA_BIN="$(command -v llama-server)"
  echo -e "${GREEN}>> llama-server já está instalado: ${LLAMA_BIN}${NC}"
elif [ -x "${INSTALL_DIR}/llama.cpp/build/bin/llama-server" ]; then
  LLAMA_BIN="${INSTALL_DIR}/llama.cpp/build/bin/llama-server"
  echo -e "${GREEN}>> llama-server compilado encontrado: ${LLAMA_BIN}${NC}"
else
  if [ "$IS_TERMUX" = true ]; then
    echo -e "${YELLOW}>> Tentando instalar pacote oficial pré-compilado (llama-cpp)...${NC}"
    if pkg install -y llama-cpp; then
      if command -v llama-server >/dev/null 2>&1; then
        LLAMA_BIN="$(command -v llama-server)"
        echo -e "${GREEN}>> llama-cpp instalado via pkg com sucesso!${NC}"
      fi
    fi
  fi

  # Fallback: compilar do código-fonte caso o pacote pré-compilado não exista
  if [ -z "$LLAMA_BIN" ]; then
    echo -e "${YELLOW}>> Pacote pré-compilado indisponível. Compilando llama.cpp do fonte (pode levar alguns minutos)...${NC}"
    if [ "$IS_TERMUX" = true ]; then
      pkg install -y cmake clang ninja make
    fi

    if [ ! -d "${INSTALL_DIR}/llama.cpp" ]; then
      git clone --depth 1 https://github.com/ggml-org/llama.cpp.git "${INSTALL_DIR}/llama.cpp"
    fi

    cmake -S "${INSTALL_DIR}/llama.cpp" -B "${INSTALL_DIR}/llama.cpp/build" \
      -DCMAKE_BUILD_TYPE=Release \
      -DGGML_OPENMP=OFF \
      -DLLAMA_CURL=OFF \
      -DLLAMA_BUILD_TESTS=OFF \
      -DLLAMA_BUILD_EXAMPLES=OFF

    cmake --build "${INSTALL_DIR}/llama.cpp/build" --target llama-server -j4

    if [ -x "${INSTALL_DIR}/llama.cpp/build/bin/llama-server" ]; then
      LLAMA_BIN="${INSTALL_DIR}/llama.cpp/build/bin/llama-server"
      echo -e "${GREEN}>> llama-server compilado com sucesso!${NC}"
    else
      echo -e "${RED}ERRO: Não foi possível instalar ou compilar o llama-server.${NC}"
      exit 1
    fi
  fi
fi

# 4. Baixar modelo Qwen 2.5 3B Instruct (Q4_K_M ~ 2.0 GB)
echo -e "${CYAN}[4/5] Verificando modelo Qwen 2.5 3B Instruct (Q4_K_M ~ 2 GB)...${NC}"
mkdir -p "${MODELS_DIR}"

if [ -f "${MODEL_FILE}" ] && [ "$(wc -c < "${MODEL_FILE}")" -gt 1500000000 ]; then
  echo -e "${GREEN}>> Modelo já baixado: ${MODEL_FILE}${NC}"
else
  echo -e "${YELLOW}>> Baixando Qwen2.5-3B-Instruct (Q4_K_M). Se a internet cair, rode bash install.sh novamente que ele continua de onde parou.${NC}"
  if command -v curl >/dev/null 2>&1; then
    curl -L -C - --retry 5 --retry-delay 3 -o "${MODEL_FILE}" "${MODEL_URL}"
  else
    wget -c --tries=5 -O "${MODEL_FILE}" "${MODEL_URL}"
  fi
  echo -e "${GREEN}>> Download concluído!${NC}"
fi

# 5. Criar comandos globais 'jarvis' e 'jarvis-update'
echo -e "${CYAN}[5/5] Criando comando global 'jarvis'...${NC}"
chmod +x "${INSTALL_DIR}/start.sh" "${INSTALL_DIR}/install.sh" "${INSTALL_DIR}/server/app.py"

if [ "$IS_TERMUX" = true ]; then
  BIN_DIR="${PREFIX}/bin"
else
  BIN_DIR="${HOME}/.local/bin"
  mkdir -p "${BIN_DIR}"
fi

cat > "${BIN_DIR}/jarvis" <<EOF
#!/usr/bin/env bash
exec "${INSTALL_DIR}/start.sh" "\$@"
EOF
chmod +x "${BIN_DIR}/jarvis"

cat > "${BIN_DIR}/jarvis-update" <<EOF
#!/usr/bin/env bash
set -e
cd "${INSTALL_DIR}"
if [ -d .git ]; then
  git pull --ff-only
  chmod +x start.sh install.sh server/app.py
  echo "J.A.R.V.I.S. atualizado com sucesso!"
else
  echo "Esta pasta foi instalada via ZIP (sem git). Baixe a nova versão e rode bash install.sh."
fi
EOF
chmod +x "${BIN_DIR}/jarvis-update"

echo ""
echo -e "${GREEN}=================================================="
echo "     INSTALAÇÃO DO J.A.R.V.I.S. CONCLUÍDA!        "
echo "==================================================${NC}"
echo -e "Para iniciar o Jarvis a qualquer momento, digite:"
echo -e "  ${CYAN}jarvis${NC}"
echo ""
echo -e "Depois abra no Chrome do celular:"
echo -e "  ${CYAN}http://localhost:8000${NC}"
echo -e "${YELLOW}Dica: no menu do Chrome, toque em 'Adicionar à tela inicial' para usar como app em tela cheia!${NC}"
echo ""
