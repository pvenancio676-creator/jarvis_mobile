# J.A.R.V.I.S. Mobile (Fase 2)

Assistente local de IA otimizado para rodar no Android via **Termux** (testado para aparelhos ARM64 como o **Poco M6 Pro 12GB RAM**), com:

- **Cérebro Local:** `Qwen 2.5 3B Instruct` (`Q4_K_M`, ~2 GB) via `llama.cpp` — rápido, econômico e sem esquentar o celular.
- **Super Memória (SQLite nativo):**
  1. **Memória de Perfil:** lembra permanentemente seu nome, WhatsApp, preferências e estilo.
  2. **Resumo Automático:** resume conversas longas em segundo plano para nunca perder o fio da meada.
  3. **Memória Longa Pesquisável (`FTS5`):** busca lembranças relevantes em conversas passadas.
- **Criação & Edição com Preview Automático:** cria e edita cardápios digitais e sites completos com ficha técnica (`jarvis_project.json`) e abre o Preview ao vivo na tela automaticamente.
- **Publicação no GitHub Pages:** cria o repositório público, faz `git push` seguro e ativa o **GitHub Pages** automaticamente devolvendo o link online.
- **Zero dependências `pip`:** servidor 100% em Python puro.

---

## Pré-requisito no Celular

Instale o **Termux** pelo **F-Droid** (não use o da Play Store): https://f-droid.org/packages/com.termux/

---

## Instalação Nova (1 comando no Termux)

```bash
pkg update -y && DEBIAN_FRONTEND=noninteractive pkg upgrade -y -o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold" && pkg install -y git && git clone https://github.com/pvenancio676-creator/jarvis_mobile.git ~/jarvis_mobile && bash ~/jarvis_mobile/install.sh
```

---

## Atualizar da Fase 1 para a Fase 2 (sem baixar o modelo de novo)

Se você já instalou a Fase 1, rode apenas:

```bash
jarvis-update && bash ~/jarvis_mobile/update.sh
```

*(Da Fase 2 em diante, basta rodar apenas `jarvis-update`!)*

---

## Conectar sua Conta do GitHub (1 única vez)

Para permitir que o Jarvis publique seus sites e cardápios no **GitHub Pages**, rode no Termux:

```bash
jarvis-github
```

O Termux vai mostrar um código de 8 dígitos e abrir o navegador para autorizar sua conta. Depois disso, o Jarvis publica qualquer projeto quando você pedir no chat ou tocar no botão **Publicar** no Preview.

---

## Como Usar

1. No Termux, digite:
   ```bash
   jarvis
   ```
2. Abra **http://localhost:8000** no Chrome (ou adicione à tela inicial para usar em tela cheia).
3. Toque no ícone de **cérebro** no topo para ver/editar a Super Memória e conferir a conexão com o GitHub.
4. Quando terminar, aperte **`Ctrl + C`** no Termux para encerrar e economizar bateria.

---

## Estrutura do Projeto

- `install.sh` — Instalador completo para Termux.
- `update.sh` — Atualizador rápido (`jarvis-update`).
- `start.sh` — Inicializador do motor `llama-server` + servidor web (`jarvis`).
- `server/app.py` — Servidor HTTP + SSE em Python puro.
- `server/memory.py` — Super Memória em SQLite (perfil, resumos e busca FTS5).
- `server/projects.py` — Gestor de projetos, ficha técnica (`jarvis_project.json`) e renderizador de cardápios/sites.
- `server/github_publisher.py` — Motor seguro de Git & GitHub Pages.
- `server/agent.py` — Coordenador de ferramentas para o Qwen 2.5 3B.
- `ui/` — Interface PWA animada estilo Jarvis.
