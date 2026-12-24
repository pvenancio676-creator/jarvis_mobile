# J.A.R.V.I.S. Mobile — Fase 4 (Qwen3-8B + Super Studio v2 + CRM)

Assistente local de IA e estúdio completo de sites rodando no Android via **Termux** (Poco M6 Pro 12GB RAM / ARM64):

- **Novo Cérebro Local:** `Qwen3-8B` (`Q3_K_M`, ~4,12 GB) rodando em modo resposta direta (sem monólogo `<think>`), mantendo consumo abaixo de 4,5 GB de RAM.
- **Orbe 3D Holográfico + Modo Conversa Livre:** esfera neural 3D em Canvas com conversa mãos-livres contínua por voz.
- **Fotos Reais & Logo + Desfazer Versão:** envie logo, foto de capa, fotos de cada prato e fotos Antes/Depois direto da galeria do celular (com compressão automática leve) + botão **↶ Desfazer** (histórico das últimas 10 versões).
- **Super Studio v2 Multi-Skill (9 Arquiteturas × 21 Nichos × 36+ Blocos):**
  - Cardápio Pro com **Pizza Meio-a-Meio** e **Cupons de Desconto** (`PRIMEIRA10`, `FRETEGRATIS`), categorias/submenus, 4 layouts e carrinho completo pro WhatsApp.
  - **Slider Antes e Depois interativo**, **Convite Digital Interativo (RSVP + Contagem Regressiva)**, **Contador Regressivo de Promoção** e **Botão Compartilhar Nativo**.
  - **21 Nichos com copy real:** Hamburgueria, Pizzaria, Açaí, Sushi, Cafeteria/Doceria, Barbearia, Clínica, Academia/Personal, Advocacia, Imobiliária, Moda/Varejo, Tech/SaaS, Oficina, Pet Shop, Assistência de Celular, Estética/Cílios/Unhas, Fotógrafo, Eventos/Convites, Reformas, Suplementos Fit e Negócios Gerais.
- **Jarvis Sócio Comercial:** **Gerador de Proposta Comercial** (página + link do protótipo + mensagem pronta pro WhatsApp) + **Mini-CRM de Clientes** no SQLite (acessível no chat e na aba **Clientes** dentro do botão do Cérebro).
- **Leitor de Prints (OCR Offline PT-BR)** + **Link Personalizado, QR Code, Exportação ZIP e GitHub Pages**.

---

## Como Atualizar para a Fase 4 (1 comando no Termux)

Aperte **`Ctrl + C`** se o Jarvis estiver rodando e digite:

```bash
jarvis-update
```

Ele vai:
1. Baixar o código novo da Fase 4.
2. Baixar o novo cérebro **`Qwen3-8B-Q3_K_M.gguf`** (~4,12 GB, com retomada automática se a internet cair).
3. Validar que o download está 100% íntegro e **apagar automaticamente o antigo Qwen 2.5 3B** (~2 GB liberados).

*(Nota: se você veio da Fase 3, rode `jarvis-update` mais uma vez logo após a primeira se ele mostrar a mensagem antiga, para disparar o script novo do `Qwen3-8B`!)*

Depois é só rodar **`jarvis`** e abrir **http://localhost:8000**!
