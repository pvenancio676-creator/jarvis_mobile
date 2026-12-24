# J.A.R.V.I.S. Mobile — Modo Turbo (Qwen 3.5 2B + Super Studio v2 + Voz + CRM)

Assistente local de IA e estúdio completo de sites rodando no Android via **Termux** (otimizado para Poco M6 Pro 12GB RAM / ARM64):

- **Cérebro Rápido & Inteligente:** `Qwen 3.5 2B` (`Q4_K_M`, ~1,28 GB) com resposta direta (`enable_thinking=False`), reaproveitamento de **KV Cache (`cache_prompt`)**, multi-thread no prefill (`-tb 6`), injeção dinâmica de ferramentas sob demanda, auto-reparo de JSON e **atalhos instantâneos (0s)** para comandos diretos.
- **Voz Completa (Escuta + Fala PT-BR):** microfone com transcrição ao vivo na caixa de texto, diagnóstico claro de permissões no Android Chrome, síntese de voz `pt-BR` destravada por toque e **Modo Conversa Livre** contínuo com Orbe 3D Holográfico.
- **Fotos Reais & Logo + Desfazer Versão:** envie logo, foto de capa, fotos de cada prato e fotos Antes/Depois direto da galeria do celular (com compressão automática leve) + botão **↶ Desfazer** (últimas 10 versões).
- **Super Studio v2 Multi-Skill (9 Arquiteturas × 21 Nichos × 36+ Blocos):**
  - Cardápio Pro com **Pizza Meio-a-Meio** e **Cupons de Desconto** (`PRIMEIRA10`, `FRETEGRATIS`), categorias/submenus, 4 layouts e carrinho completo pro WhatsApp.
  - **Slider Antes e Depois interativo**, **Convite Digital Interativo (RSVP + Contagem Regressiva)**, **Contador Regressivo de Promoção** e **Botão Compartilhar Nativo**.
  - **21 Nichos com copy real:** Hamburgueria, Pizzaria, Açaí, Sushi, Cafeteria/Doceria, Barbearia, Clínica, Academia/Personal, Advocacia, Imobiliária, Moda/Varejo, Tech/SaaS, Oficina, Pet Shop, Assistência de Celular, Estética/Cílios/Unhas, Fotógrafo, Eventos/Convites, Reformas, Suplementos Fit e Negócios Gerais.
- **Jarvis Sócio Comercial:** **Gerador de Proposta Comercial** (página + link do protótipo + mensagem pronta pro WhatsApp) + **Mini-CRM de Clientes** no SQLite (acessível no chat e na aba **Clientes** dentro do botão do Cérebro).
- **Leitor de Prints (OCR Offline PT-BR)** + **Link Personalizado, QR Code, Exportação ZIP e GitHub Pages**.

---

## Como Atualizar no Termux

Aperte **`Ctrl + C`** se o Jarvis estiver rodando e rode:

```bash
git -C ~/jarvis_mobile pull --ff-only && jarvis-update
```

Ele vai automaticamente:
1. Baixar o código novo (Turbo + Voz Corrigida).
2. Baixar o **`Qwen3.5-2B-Q4_K_M.gguf`** (~1,28 GB, com retomada automática se a internet cair).
3. Validar que o download está 100% íntegro e **apagar automaticamente os modelos antigos (`Qwen3-8B` / `Qwen 2.5 3B`)**, liberando até ~4 GB no celular!

*(Nas próximas atualizações, apenas `jarvis-update` já se atualiza e reinicia sozinho!)*

Depois é só rodar **`jarvis`** e abrir **http://localhost:8000** no **Google Chrome**!
