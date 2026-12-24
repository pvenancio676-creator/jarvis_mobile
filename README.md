# J.A.R.V.I.S. Mobile (Fase 1)

Assistente local de IA otimizado para rodar no Android via **Termux** (testado para aparelhos ARM64 como o **Poco M6 Pro 12GB RAM**), com:

- **Cérebro Local:** `Qwen 2.5 3B Instruct` (`Q4_K_M`, ~2 GB) via `llama.cpp` — rápido, econômico e sem esquentar o celular.
- **Interface PWA Futurista:** Orbe animado estilo Jarvis, telemetria de status em tempo real, chat com streaming, microfone/voz do navegador e painel de **Preview ao Vivo** integrado.
- **Zero dependências `pip`:** servidor em Python puro para instalar sem erros no Termux.
- **Projetos acessíveis:** arquivos gerados salvos em `/sdcard/JarvisProjetos` (visíveis direto no Gerenciador de Arquivos do celular).

---

## Pré-requisito no Celular

1. Instale o **Termux** pelo **F-Droid** (não use o da Play Store, pois está desatualizado).
   - Link oficial do F-Droid: https://f-droid.org/packages/com.termux/

---

## Instalação Rápida (1 comando no Termux)

Como este repositório é **privado**, existem 2 formas simples de instalar:

### Opção A — Direto do GitHub (Recomendado, permite atualizar com `jarvis-update`)
Cole este comando no Termux:

```bash
pkg update -y && pkg install -y git gh && gh auth login -p https -w && gh repo clone pvenancio676-creator/jarvis_mobile ~/jarvis_mobile && bash ~/jarvis_mobile/install.sh
```

> Durante o `gh auth login`, o Termux vai mostrar um código de 8 dígitos e abrir o navegador para você confirmar seu login no GitHub. Depois disso ele clona e instala tudo sozinho!

### Opção B — Baixando o ZIP pelo navegador do celular
1. No Chrome do celular, abra o repositório no GitHub, toque em **Code → Download ZIP**.
2. Abra o Termux e rode:

```bash
termux-setup-storage && pkg install -y unzip && unzip -o ~/storage/downloads/jarvis_mobile-main.zip -d ~ && rm -rf ~/jarvis_mobile && mv ~/jarvis_mobile-main ~/jarvis_mobile && bash ~/jarvis_mobile/install.sh
```

---

## Como Usar

Depois de instalado, sempre que quiser ligar o Jarvis, basta abrir o Termux e digitar:

```bash
jarvis
```

Ele vai carregar o modelo Qwen 2.5 3B e abrir automaticamente no navegador em:
- **http://localhost:8000**

> **Dica de App em Tela Cheia:** No Google Chrome, com `http://localhost:8000` aberto, toque no menu (**⋮**) → **Adicionar à tela inicial**. O Jarvis ganha um ícone próprio e abre em tela cheia igual a um aplicativo nativo!

Quando terminar de usar, volte no Termux e aperte **`Ctrl + C`** para encerrar a IA e economizar bateria.

---

## Como Atualizar nas Próximas Fases

Quando adicionarmos a **Fase 2 (Preview Automático + Ferramentas)** e a **Fase 3 (Super Studio + Skills)**, basta rodar no Termux:

```bash
jarvis-update
```

---

## Estrutura do Projeto

- `install.sh` — Instalador completo para Termux.
- `start.sh` — Inicializador do motor `llama-server` + servidor web.
- `server/app.py` — Backend Python puro com streaming SSE.
- `ui/` — Interface PWA animada estilo Jarvis (`index.html`, `style.css`, `app.js`, `manifest.json`).
- `projects/` — Pasta fallback de projetos (no Android usa `/sdcard/JarvisProjetos`).
