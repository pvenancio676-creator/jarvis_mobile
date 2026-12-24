# J.A.R.V.I.S. Mobile — Fase 3 (Super Studio)

Assistente local de IA otimizado para rodar no Android via **Termux** (Poco M6 Pro 12GB RAM / ARM64), combinando:

- **Orbe 3D Holográfico Neural:** esfera 3D em Canvas de alta resolução com anéis orbitais inclinados, conexões neurais e transições delicadas por estado (*espera, ouvindo, pensando, criando, falando*).
- **Super Studio Multi-Skill (4 Camadas):**
  - **7 Arquiteturas:** Cardápio/Delivery Pro, Landing de Vendas, Institucional/Serviços, Catálogo de Loja, Portfólio Criativo, Dashboard Analytics e BioLink Pro.
  - **14 Nichos com Copy Real:** Hamburgueria, Pizzaria, Açaí/Sorveteria, Sushi, Cafeteria/Doceria, Barbearia/Salão, Clínica/Saúde, Academia/Personal, Advocacia/Consultoria, Imobiliária, Moda/Varejo, Tech/SaaS, Oficina/Auto e Negócios Gerais.
  - **10 Direções de Arte + 10 Backgrounds Animados + Micro-Sons Web Audio API.**
  - **35+ Blocos Responsivos (320px até PC 4K):** Cardápio Pro (categorias, submenus, 4 layouts, modal de variações/adicionais, carrinho WhatsApp completo), 9 Heroes, Bento Grid, Planos c/ toggle Mensal/Anual, Agendamento WhatsApp, Galeria c/ Lightbox, Gráficos SVG animados (estilo BorgUI / Evil Charts) e muito mais.
- **Leitor de Prints de Cardápio (OCR Offline PT-BR):** envie 1 ou vários prints de cardápio/WhatsApp pelo botão de imagem e o Jarvis lê tudo offline com **Tesseract PT-BR** e monta o cardápio digital completo.
- **Super Memória (SQLite):** Perfil permanente + Resumo automático + Memória longa pesquisável (`FTS5`).
- **Link Personalizado + SEO WhatsApp + QR Code + Exportação ZIP + GitHub Pages.**

---

## Como Atualizar da Fase 2 para a Fase 3 (sem baixar o Qwen de novo)

No Termux, rode apenas:

```bash
jarvis-update
```

Ele atualiza o código, instala o **Tesseract OCR** e baixa o pacote **Português (`por`)** automaticamente (~4 MB). Depois é só digitar `jarvis`!

---

## Instalação Nova (1 comando no Termux do F-Droid)

```bash
pkg update -y && DEBIAN_FRONTEND=noninteractive pkg upgrade -y -o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold" && pkg install -y git && git clone https://github.com/pvenancio676-creator/jarvis_mobile.git ~/jarvis_mobile && bash ~/jarvis_mobile/install.sh
```

Para conectar ao GitHub (1 única vez):
```bash
jarvis-github
```

---

## Comandos Principais

- `jarvis` — Liga o motor Qwen 2.5 3B + Interface PWA em **http://localhost:8000** (`Ctrl + C` para desligar e poupar bateria).
- `jarvis-update` — Atualiza o Jarvis para novas versões.
- `jarvis-github` — Conecta/reconecta sua conta do GitHub para publicar no GitHub Pages.
