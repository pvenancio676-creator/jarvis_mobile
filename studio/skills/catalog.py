#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - Sistema Multi-Skill em 4 Camadas
1. Arquitetura (7): cardapio_delivery, landing_vendas, institucional_servicos,
   catalogo_loja, portfolio_criativo, dashboard_analytics, biolink_pro
2. Nicho & Copy Real (14): hamburgueria, pizzaria, acai_sorveteria, sushi_japones,
   cafeteria_doceria, barbearia_salao, clinica_saude, academia_personal,
   advocacia_consultoria, imobiliaria, moda_varejo, tech_saas, oficina_auto, geral_negocios
3. Direção de Arte (10): food_vibrante, luxo_editorial, cyber_futurista, minimal_apple,
   organico_natural, corporativo_premium, neon_dark, glass_moderno, barber_classic, pastel_doceria
4. Interatividade (5): motion_premium, micro_sons_cobra, carrinho_whatsapp_pro,
   agendamento_whatsapp, graficos_borg_evil

Garante que mesmo o Qwen 2.5 3B gere sites 100% completos com textos persuasivos reais
(zero esqueleto vazio / zero Lorem Ipsum).
"""

import re
from typing import Any, Dict, List, Tuple


def _matches_kw(text: str, kw: str) -> bool:
    if len(kw) <= 3:
        return bool(re.search(rf"\b{re.escape(kw)}\b", text))
    return kw in text

ARCHITECTURE_SKILLS: Dict[str, Dict[str, Any]] = {
    "cardapio_delivery": {
        "name": "Cardápio Digital & Delivery Pro",
        "type": "cardapio",
        "nav_style": "nav_menu_app",
        "hero": "hero_store_cover",
        "default_sections": ["hero_store_cover", "menu_pro", "google_reviews", "testimonials", "location_hours"],
        "keywords": ["cardapio", "cardápio", "delivery", "lanche", "restaurante", "menu", "pedido", "comida", "ifood"],
    },
    "landing_vendas": {
        "name": "Landing Page de Alta Conversão",
        "type": "site",
        "nav_style": "nav_announcement",
        "hero": "hero_impact",
        "default_sections": [
            "hero_impact", "logo_marquee", "bento_grid", "how_it_works",
            "comparison", "pricing_table", "testimonials", "faq_accordion", "cta_banner"
        ],
        "keywords": ["landing", "vendas", "conversão", "conversao", "lançamento", "curso", "infoproduto", "captura"],
    },
    "institucional_servicos": {
        "name": "Site Institucional & Serviços",
        "type": "site",
        "nav_style": "nav_glass",
        "hero": "hero_split",
        "default_sections": [
            "hero_split", "trust_badges", "services_grid", "about_story",
            "booking_whatsapp", "testimonials", "faq_accordion", "location_hours"
        ],
        "keywords": ["site", "empresa", "serviço", "servico", "agendamento", "clínica", "clinica", "barbearia", "salão", "escritório", "oficina", "consultoria"],
    },
    "catalogo_loja": {
        "name": "Catálogo Digital / Vitrine de Loja",
        "type": "catalogo",
        "nav_style": "nav_announcement",
        "hero": "hero_store_cover",
        "default_sections": ["hero_store_cover", "trust_badges", "menu_pro", "testimonials", "faq_accordion", "location_hours"],
        "keywords": ["catalogo", "catálogo", "loja", "vitrine", "produtos", "roupa", "moda", "varejo", "boutique", "perfume"],
    },
    "portfolio_criativo": {
        "name": "Portfólio Criativo & Agência",
        "type": "site",
        "nav_style": "nav_minimal",
        "hero": "hero_editorial",
        "default_sections": ["hero_editorial", "bento_grid", "gallery_portfolio", "about_story", "testimonials", "cta_banner"],
        "keywords": ["portfolio", "portfólio", "agência", "agencia", "designer", "fotógrafo", "fotografo", "freelancer", "arquiteto"],
    },
    "dashboard_analytics": {
        "name": "Dashboard & Painel de Métricas",
        "type": "dashboard",
        "nav_style": "nav_dashboard",
        "hero": "hero_bento",
        "default_sections": ["hero_bento", "kpi_cards", "charts_section", "data_table", "activity_feed"],
        "keywords": ["dashboard", "painel", "gráfico", "grafico", "métricas", "metricas", "analytics", "relatório", "relatorio"],
    },
    "biolink_pro": {
        "name": "BioLink Pro (Instagram / TikTok)",
        "type": "biolink",
        "nav_style": "none",
        "hero": "hero_biolink",
        "default_sections": ["hero_biolink", "biolink_links", "location_hours"],
        "keywords": ["biolink", "bio", "linktree", "links", "instagram"],
    },
    "convite_evento": {
        "name": "Convite Digital Interativo (RSVP)",
        "type": "convite",
        "nav_style": "none",
        "hero": "hero_editorial",
        "default_sections": ["hero_editorial", "event_invite"],
        "keywords": ["convite", "aniversário", "aniversario", "casamento", "evento", "festa", "formatura", "chá de", "rsvp"],
    },
    "proposta_comercial": {
        "name": "Proposta Comercial Profissional",
        "type": "proposta",
        "nav_style": "nav_minimal",
        "hero": "hero_editorial",
        "default_sections": ["hero_editorial", "proposal_block", "trust_badges", "faq_accordion"],
        "keywords": ["proposta", "orçamento", "orcamento", "comercial"],
    },
    "monte_seu": {
        "name": "Monte o Seu (Passo-a-Passo)",
        "type": "cardapio",
        "nav_style": "nav_store",
        "hero": "hero_store_cover",
        "default_sections": ["hero_store_cover", "build_your_own", "menu_pro", "google_reviews", "location_hours"],
        "keywords": ["monte o seu", "monte seu", "montar açaí", "montar acai", "montar poke", "montar marmita", "montar pizza", "customizar pedido"],
    },
    "catalogo_comparador": {
        "name": "Catálogo Pro com Filtros & Comparador",
        "type": "catalogo",
        "nav_style": "nav_store",
        "hero": "hero_split",
        "default_sections": ["hero_split", "catalog_filter_compare", "live_calculator", "testimonials", "location_hours"],
        "keywords": ["comparador", "comparar", "filtro de preço", "imóveis", "imoveis", "veículos", "veiculos", "carros", "concessionária", "celulares", "catálogo avançado"],
    },
    "quiz_funil": {
        "name": "Quiz Interativo / Funil de Diagnóstico",
        "type": "landing",
        "nav_style": "nav_minimal",
        "hero": "hero_centered",
        "default_sections": ["hero_centered", "interactive_quiz", "testimonials", "faq_accordion", "cta_banner"],
        "keywords": ["quiz", "diagnóstico", "diagnostico", "funil", "questionário", "questionario", "teste interativo"],
    },
    "simulador_calc": {
        "name": "Simulador / Calculadora em Tempo Real",
        "type": "landing",
        "nav_style": "nav_minimal",
        "hero": "hero_split",
        "default_sections": ["hero_split", "live_calculator", "services_grid", "testimonials", "location_hours"],
        "keywords": ["calculadora", "simulador", "simular", "calcular", "metro quadrado", "m2", "parcelas", "financiamento", "energia solar", "calorias", "imc"],
    },
    "blog_portal": {
        "name": "Blog / Portal Editorial & Artigos",
        "type": "institucional",
        "nav_style": "nav_glass",
        "hero": "hero_editorial",
        "default_sections": ["hero_editorial", "blog_articles", "timeline_story", "cta_banner", "location_hours"],
        "keywords": ["blog", "artigos", "notícias", "noticias", "portal", "revista", "conteúdo", "conteudo"],
    },
    "recibo_orcamento": {
        "name": "Gerador de Recibo & Orçamento PDF",
        "type": "sistema",
        "nav_style": "nav_minimal",
        "hero": "hero_editorial",
        "default_sections": ["hero_editorial", "receipt_builder"],
        "keywords": ["recibo", "gerador de orçamento", "gerador de orcamento", "ordem de serviço", "os", "nota de serviço", "comprovante pdf"],
    },
    "area_vip": {
        "name": "Área VIP / Catálogo Atacado com Senha",
        "type": "catalogo",
        "nav_style": "nav_store",
        "hero": "hero_store_cover",
        "default_sections": ["hero_store_cover", "menu_pro", "location_hours"],
        "keywords": ["área vip", "area vip", "atacado", "com senha", "protegido por senha", "tabela secreta", "pin", "exclusivo"],
    },
}

ART_SKILLS: Dict[str, List[str]] = {
    "food_vibrante": ["hamburguer", "burger", "pizza", "lanche", "churrasco", "vibrante", "laranja"],
    "luxo_editorial": ["luxo", "premium", "sofisticado", "dourado", "ouro", "advocacia", "imobiliaria", "editorial", "elegante", "sushi", "fino"],
    "cyber_futurista": ["cyber", "futurista", "tech", "ia", "saas", "neon azul", "ciano", "jarvis", "dashboard", "software"],
    "minimal_apple": ["minimal", "minimalista", "clean", "limpo", "claro", "branco", "apple", "clínica", "clinica", "odonto"],
    "organico_natural": ["natural", "orgânico", "organico", "verde", "fit", "saudável", "salada", "cafeteria", "estética"],
    "corporativo_premium": ["corporativo", "azul", "empresa", "b2b", "contabilidade", "consultoria"],
    "neon_dark": ["roxo", "neon", "açaí", "acai", "balada", "gamer", "energia", "academia"],
    "glass_moderno": ["glass", "vidro", "moderno", "translúcido", "app"],
    "barber_classic": ["barbearia", "barber", "navalha", "corte", "barba", "oficina", "mecânica"],
    "pastel_doceria": ["doce", "doceria", "bolo", "confeitaria", "rosa", "sorvete", "salão", "unha", "maquiagem"],
}

INTERACTION_SKILLS: Dict[str, Dict[str, Any]] = {
    "motion_premium": {"animation": "dinamica", "desc": "Animações fluidas de scroll reveal, tilt 3D e spotlight"},
    "micro_sons_cobra": {"sound_fx": True, "desc": "Efeitos sonoros táteis sutis via Web Audio API"},
    "carrinho_whatsapp_pro": {"block": "menu_pro", "desc": "Carrinho flutuante com variações, adicionais e checkout WhatsApp"},
    "agendamento_whatsapp": {"block": "booking_whatsapp", "desc": "Formulário de reserva de horário enviado pronto no WhatsApp"},
    "graficos_borg_evil": {"blocks": ["kpi_cards", "charts_section"], "desc": "Cards KPI animados e gráficos SVG estilo BorgUI/Evil Charts"},
}

NICHE_SKILLS: Dict[str, Dict[str, Any]] = {
    "hamburgueria": {
        "keywords": ["hamburgueria", "burger", "hamburguer", "hambúrguer", "smash", "lanche", "lanchonete", "brasa"],
        "arch": "cardapio_delivery",
        "art": "food_vibrante",
        "emoji": "🍔",
        "menu_layout": "lista_ifood",
        "tagline": "Smash burgers artesanais feitos na brasa com blend 100% bovino e entrega quentinha.",
        "items": [
            {
                "name": "Brasa Clássico 180g", "category": "Burgers", "subcategory": "Artesanais",
                "desc": "Pão brioche selado na manteiga, blend bovino 180g na brasa, queijo cheddar inglês, cebola caramelizada e maionese da casa.",
                "price": "R$ 32,90", "old_price": "R$ 36,90", "tags": ["Mais Pedido", "Promoção"], "featured": True,
                "variants": [{"name": "Simples (180g)", "price": 32.9}, {"name": "Duplo (360g)", "price": 44.9}],
                "addons": [{"name": "Bacon crocante", "price": 6.0}, {"name": "Cheddar extra", "price": 5.0}, {"name": "Molho defumado", "price": 3.5}],
            },
            {
                "name": "Smash Duplo Bacon", "category": "Burgers", "subcategory": "Smash",
                "desc": "Dois discos smash 90g com crostinha perfeita, dobro de queijo prato, tiras de bacon artesanal e picles.",
                "price": "R$ 34,90", "tags": ["Mais Pedido"], "featured": True,
                "addons": [{"name": "Bacon extra", "price": 6.0}, {"name": "Onion rings", "price": 7.0}],
            },
            {
                "name": "Combo Casal na Brasa", "category": "Combos",
                "desc": "2 Burgers Clássicos + 1 Batata Rústica Grande com cheddar e bacon + 2 Refrigerantes lata.",
                "price": "R$ 79,90", "old_price": "R$ 92,00", "tags": ["Promoção", "Combo"], "featured": True,
            },
            {
                "name": "Batata Rústica Suprema", "category": "Porções",
                "desc": "350g de batatas crocantes temperadas com páprica defumada, alecrim e molho de cheddar cremoso.",
                "price": "R$ 22,90",
            },
            {
                "name": "Milkshake de Nutella 400ml", "category": "Bebidas",
                "desc": "Sorvete de baunilha batido com creme de avelã original e chantilly.",
                "price": "R$ 19,90", "tags": ["Novo"],
            },
            {
                "name": "Coca-Cola Lata 350ml", "category": "Bebidas",
                "desc": "Original ou Zero Açúcar, trincando de gelada.",
                "price": "R$ 7,50",
            },
        ],
        "testimonials": [
            {"author": "Lucas Andrade", "role": "Pediu via WhatsApp", "text": "Melhor burger da cidade! Chegou quentinho, pão super macio e bacon bem crocante.", "stars": 5},
            {"author": "Mariana Costa", "role": "Cliente recorrente", "text": "O combo casal vale muito a pena. O atendimento no WhatsApp é super rápido.", "stars": 5},
            {"author": "Rafael Lima", "role": "Avaliação Google", "text": "Ponto da carne impecável e a batata com páprica vicia demais!", "stars": 5},
        ],
    },
    "pizzaria": {
        "keywords": ["pizzaria", "pizza", "forno", "massa", "italiana", "esfiha"],
        "arch": "cardapio_delivery",
        "art": "food_vibrante",
        "emoji": "🍕",
        "menu_layout": "lista_ifood",
        "tagline": "Massa de fermentação natural 48h assada em forno a lenha com ingredientes selecionados.",
        "items": [
            {
                "name": "Calabresa Artesanal", "category": "Pizzas", "subcategory": "Tradicionais",
                "desc": "Molho de tomate pelati, mussarela especial, calabresa fatiada fina, cebola roxa e orégano fresco.",
                "price": "R$ 54,90", "tags": ["Mais Pedido"], "featured": True,
                "variants": [{"name": "Média (6 fatias)", "price": 46.9}, {"name": "Grande (8 fatias)", "price": 54.9}, {"name": "Família (12 fatias)", "price": 72.9}],
                "addons": [{"name": "Borda de Catupiry original", "price": 12.0}, {"name": "Borda de Cheddar", "price": 10.0}],
            },
            {
                "name": "Margherita D.O.P.", "category": "Pizzas", "subcategory": "Tradicionais",
                "desc": "Molho artesanal, mussarela de búfala, tomate cereja confit, manjericão fresco e fio de azeite extra virgem.",
                "price": "R$ 58,90", "tags": ["Vegano / Leve"],
                "variants": [{"name": "Média (6 fatias)", "price": 49.9}, {"name": "Grande (8 fatias)", "price": 58.9}],
                "addons": [{"name": "Borda de Catupiry original", "price": 12.0}],
            },
            {
                "name": "Frango com Catupiry Premium", "category": "Pizzas", "subcategory": "Especiais",
                "desc": "Peito de frango desfiado e temperado na casa, coberto com camada generosa de Catupiry original.",
                "price": "R$ 59,90", "tags": ["Mais Pedido"], "featured": True,
                "variants": [{"name": "Média (6 fatias)", "price": 51.9}, {"name": "Grande (8 fatias)", "price": 59.9}],
            },
            {
                "name": "Chocolate Belga com Morango", "category": "Pizzas", "subcategory": "Doces",
                "desc": "Ganache cremosa de chocolate ao leite, morangos frescos fatiados e raspas de chocolate.",
                "price": "R$ 49,90", "tags": ["Doce"], "featured": True,
            },
            {
                "name": "Combo Família + Refri 2L", "category": "Combos",
                "desc": "1 Pizza Grande Salgada + 1 Pizza Broto Doce + 1 Refrigerante 2 Litros.",
                "price": "R$ 89,90", "old_price": "R$ 104,00", "tags": ["Promoção"], "featured": True,
            },
            {
                "name": "Guaraná Antarctica 2L", "category": "Bebidas",
                "desc": "Garrafa 2 litros gelada.",
                "price": "R$ 14,00",
            },
        ],
        "testimonials": [
            {"author": "Camila Ferreira", "role": "Cliente fiel", "text": "A massa leve de fermentação natural faz toda diferença. Borda de catupiry surreal!", "stars": 5},
            {"author": "Thiago Souza", "role": "Pediu no delivery", "text": "Chegou antes do prazo e pelando de quente. Melhor pizzaria da região.", "stars": 5},
            {"author": "Fernanda Dias", "role": "Avaliação Google", "text": "A pizza doce de chocolate com morango é perfeita. Recomendo demais!", "stars": 5},
        ],
    },
    "acai_sorveteria": {
        "keywords": ["acai", "açaí", "sorveteria", "sorvete", "gelato", "milkshake", "cupuaçu"],
        "arch": "cardapio_delivery",
        "art": "neon_dark",
        "emoji": "🍨",
        "menu_layout": "grade_visual",
        "tagline": "Açaí cremoso de verdade, sem cristais de gelo, montado do seu jeito com toppings frescos.",
        "items": [
            {
                "name": "Monte seu Açaí", "category": "Açaí no Copo",
                "desc": "Açaí puro super cremoso. Escolha o tamanho e turbine com seus acompanhamentos favoritos.",
                "price": "R$ 18,90", "tags": ["Mais Pedido"], "featured": True,
                "variants": [{"name": "Copo 300ml", "price": 18.9}, {"name": "Copo 500ml", "price": 24.9}, {"name": "Copo 700ml", "price": 31.9}],
                "addons": [{"name": "Leite Ninho", "price": 3.5}, {"name": "Nutella", "price": 6.0}, {"name": "Morango fresco", "price": 4.5}, {"name": "Paçoca", "price": 2.5}, {"name": "Granola crocante", "price": 2.5}],
            },
            {
                "name": "Taça Ninho com Nutella 500ml", "category": "Especiais da Casa",
                "desc": "Camadas generosas de açaí, creme de Leite Ninho, Nutella original e morangos selecionados.",
                "price": "R$ 29,90", "old_price": "R$ 33,90", "tags": ["Promoção", "Mais Pedido"], "featured": True,
            },
            {
                "name": "Barca de Açaí 1 Litro", "category": "Para Compartilhar",
                "desc": "Ideal para 2 a 3 pessoas! Acompanha 6 toppings separados para montar na hora.",
                "price": "R$ 54,90", "tags": ["Combo"], "featured": True,
            },
            {
                "name": "Creme de Cupuaçu 400ml", "category": "Cremes & Gelatos",
                "desc": "Cremoso, refrescante e equilibrado. Combina perfeitamente com leite condensado e castanha.",
                "price": "R$ 22,90",
            },
        ],
    },
    "sushi_japones": {
        "keywords": ["sushi", "japonês", "japones", "temaki", "sashimi", "poke", "oriental"],
        "arch": "cardapio_delivery",
        "art": "luxo_editorial",
        "emoji": "🍣",
        "menu_layout": "editorial_fino",
        "tagline": "Alta gastronomia japonesa com cortes frescos do dia e apresentação impecável.",
        "items": [
            {"name": "Combinado Chef 24 Peças", "category": "Combinados", "desc": "8 sashimis de salmão, 8 uramakis filadélfia, 4 niguiris e 4 hot rolls crocantes.", "price": "R$ 89,90", "tags": ["Mais Pedido"], "featured": True},
            {"name": "Temaki Salmão Completo", "category": "Temakis", "desc": "Alga crocante, arroz temperado, cubos generosos de salmão fresco, cream cheese e cebolinha.", "price": "R$ 34,90", "featured": True},
            {"name": "Hot Roll Especial (10 un)", "category": "Quentes", "desc": "Empanado na farinha panko com tarê artesanal e gergelim tostado.", "price": "R$ 32,90", "tags": ["Promoção"]},
            {"name": "Sashimi de Salmão (12 fatias)", "category": "Sashimis", "desc": "Cortes altos e frescos de salmão chileno selecionado.", "price": "R$ 54,90"},
        ],
    },
    "cafeteria_doceria": {
        "keywords": ["cafeteria", "café", "cafe", "doceria", "confeitaria", "bolo", "padaria", "brownie", "brigadeiro"],
        "arch": "cardapio_delivery",
        "art": "pastel_doceria",
        "emoji": "☕",
        "menu_layout": "grade_visual",
        "tagline": "Cafés especiais moídos na hora e doces artesanais feitos diariamente com afeto.",
        "items": [
            {"name": "Bolo Vulcão de Ninho c/ Nutella", "category": "Bolos & Tortas", "desc": "Massa fofinha de cacau com calda cremosa transbordando.", "price": "R$ 26,90", "tags": ["Mais Pedido"], "featured": True},
            {"name": "Cappuccino Italiano Cremoso", "category": "Cafés Especiais", "desc": "Espresso duplo, leite vaporizado aveludado e toque de cacau 50%.", "price": "R$ 15,90", "featured": True},
            {"name": "Caixa 6 Brigadeiros Gourmet", "category": "Doces Finos", "desc": "Sabores sortidos: belga, pistache, ninho e churros.", "price": "R$ 28,00", "tags": ["Presente"]},
            {"name": "Brownie Recheado com Doce de Leite", "category": "Doces Finos", "desc": "Casquinha crocante por fora e super úmido por dentro.", "price": "R$ 14,90"},
        ],
    },
    "barbearia_salao": {
        "keywords": ["barbearia", "barber", "corte", "barba", "cabelo", "salão", "salao", "beleza", "estética", "estetica", "manicure", "unha", "sobrancelha"],
        "arch": "institucional_servicos",
        "art": "barber_classic",
        "emoji": "💈",
        "tagline": "Estilo afiado, ambiente exclusivo e atendimento com hora marcada sem filas.",
        "services": [
            {"icon": "✂️", "name": "Corte Degradê / Navalhado", "desc": "Consultoria de visagismo, lavagem, corte preciso e finalização com pomada premium.", "price": "R$ 45,00"},
            {"icon": "🪒", "name": "Barba Terapia com Toalha Quente", "desc": "Modelagem completa na navalha, óleo essencial e hidratação pós-barba.", "price": "R$ 35,00"},
            {"icon": "👑", "name": "Combo Corte + Barba + Sobrancelha", "desc": "O pacote completo para sair renovado com economia.", "price": "R$ 70,00"},
        ],
        "plans": [
            {"name": "Plano Essencial", "price": "R$ 99/mês", "desc": "Cortes ilimitados de segunda a quinta.", "features": ["Cortes ilimitados", "Agendamento prioritário", "Café ou água cortesia"]},
            {"name": "Clube VIP Completo", "price": "R$ 159/mês", "desc": "Corte e barba sempre alinhados o mês inteiro.", "popular": True, "features": ["Corte e barba ilimitados", "Sobrancelha inclusa", "10% off em produtos", "Bebida gelada cortesia"]},
            {"name": "Avulso Premium", "price": "R$ 70", "desc": "Combo completo sem mensalidade.", "features": ["Corte + Barba + Lavagem", "Toalha quente relaxante", "Finalização completa"]},
        ],
        "testimonials": [
            {"author": "Gabriel Rocha", "role": "Membro Clube VIP", "text": "Atendimento pontual, ambiente top e o melhor degradê que já fiz.", "stars": 5},
            {"author": "Matheus Silva", "role": "Cliente há 2 anos", "text": "Agendar pelo WhatsApp em 1 clique facilita demais. Nunca atrasam!", "stars": 5},
            {"author": "Diego Martins", "role": "Avaliação Google", "text": "A barba com toalha quente é outro nível. Super recomendo.", "stars": 5},
        ],
    },
    "clinica_saude": {
        "keywords": ["clínica", "clinica", "dentista", "odonto", "médico", "medico", "psicólogo", "psicologo", "fisio", "nutri", "saúde", "saude", "harmonização"],
        "arch": "institucional_servicos",
        "art": "minimal_apple",
        "emoji": "🩺",
        "tagline": "Atendimento humanizado, tecnologia moderna e cuidado personalizado para a sua saúde.",
        "services": [
            {"icon": "🩺", "name": "Avaliação Completa", "desc": "Diagnóstico detalhado e plano de tratamento individualizado.", "price": "Agende"},
            {"icon": "✨", "name": "Procedimentos Modernos", "desc": "Equipamentos de última geração para resultados naturais e seguros.", "price": "Sob consulta"},
            {"icon": "🤝", "name": "Acompanhamento Contínuo", "desc": "Suporte próximo em todas as etapas do seu cuidado.", "price": "Incluso"},
        ],
    },
    "academia_personal": {
        "keywords": ["academia", "personal", "treino", "fitness", "crossfit", "pilates", "musculação", "emagrecimento"],
        "arch": "landing_vendas",
        "art": "neon_dark",
        "emoji": "💪",
        "tagline": "Treinos estratégicos e acompanhamento de perto para transformar seu físico com consistência.",
        "services": [
            {"icon": "🏋️", "name": "Treino Personalizado", "desc": "Planilha montada 100% para sua rotina, biotipo e objetivo.", "price": "R$ 149/mês"},
            {"icon": "🥗", "name": "Orientação de Rotina", "desc": "Ajustes práticos para acelerar resultados sem dietas malucas.", "price": "Incluso"},
            {"icon": "📲", "name": "Suporte Direto no WhatsApp", "desc": "Correção de execução por vídeo e ajustes semanais.", "price": "Diário"},
        ],
    },
    "advocacia_consultoria": {
        "keywords": ["advocacia", "advogado", "jurídico", "juridico", "direito", "contabilidade", "contador", "consultoria", "financeiro"],
        "arch": "institucional_servicos",
        "art": "luxo_editorial",
        "emoji": "⚖️",
        "tagline": "Assessoria estratégica com rigor técnico, sigilo absoluto e foco na resolução ágil do seu caso.",
        "services": [
            {"icon": "⚖️", "name": "Consultoria Preventiva", "desc": "Análise jurídica completa para proteger seu patrimônio e seus contratos.", "price": "Sob consulta"},
            {"icon": "📑", "name": "Atuação Especializada", "desc": "Representação técnica ágil e acompanhamento transparente em cada etapa.", "price": "Sob consulta"},
            {"icon": "🛡️", "name": "Atendimento Digital", "desc": "Reuniões presenciais ou online com praticidade e segurança.", "price": "Agende"},
        ],
    },
    "imobiliaria": {
        "keywords": ["imobiliária", "imobiliaria", "corretor", "imóvel", "imovel", "casa", "apartamento", "aluguel"],
        "arch": "portfolio_criativo",
        "art": "luxo_editorial",
        "emoji": "🏡",
        "tagline": "Curadoria dos melhores imóveis da região com atendimento consultivo do primeiro contato às chaves.",
        "gallery": [
            {"title": "Residencial Vista Parque", "category": "Apartamentos", "desc": "3 suítes • 142m² • Varanda gourmet e lazer completo.", "emoji": "🏢"},
            {"title": "Casa Contemporânea Condomínio", "category": "Casas", "desc": "4 dormitórios • Piscina aquecida • 320m² construídos.", "emoji": "🏡"},
            {"title": "Cobertura Duplex Premium", "category": "Alto Padrão", "desc": "Vista panorâmica • 210m² • Acabamento impecável.", "emoji": "🌆"},
        ],
    },
    "moda_varejo": {
        "keywords": ["loja", "roupa", "moda", "boutique", "calçados", "tênis", "acessórios", "perfume", "eletrônicos", "catalogo", "catálogo"],
        "arch": "catalogo_loja",
        "art": "minimal_apple",
        "emoji": "🛍️",
        "menu_layout": "grade_visual",
        "tagline": "Peças selecionadas com estilo, envio rápido e atendimento personalizado no WhatsApp.",
        "items": [
            {"name": "Conjunto Oversized Premium", "category": "Lançamentos", "desc": "Algodão egípcio 240g com caimento impecável e toque macio.", "price": "R$ 189,90", "tags": ["Mais Pedido"], "featured": True, "variants": [{"name": "Tamanho P", "price": 189.9}, {"name": "Tamanho M", "price": 189.9}, {"name": "Tamanho G", "price": 189.9}, {"name": "Tamanho GG", "price": 189.9}]},
            {"name": "Jaqueta Streetwear Essential", "category": "Destaque", "desc": "Forro confortável, acabamento reforçado e design atemporal.", "price": "R$ 249,90", "old_price": "R$ 289,90", "tags": ["Promoção"], "featured": True},
            {"name": "Tênis Urban Comfort", "category": "Calçados", "desc": "Solado anatômico ultraleve para usar o dia todo.", "price": "R$ 299,90", "tags": ["Novo"]},
        ],
    },
    "tech_saas": {
        "keywords": ["saas", "software", "app", "aplicativo", "tecnologia", "ia", "automação", "automacao", "startup", "sistema", "dashboard"],
        "arch": "landing_vendas",
        "art": "cyber_futurista",
        "emoji": "🚀",
        "tagline": "Tecnologia inteligente que automatiza processos, economiza horas e escala seus resultados.",
        "services": [
            {"icon": "⚡", "name": "Automação em Tempo Real", "desc": "Elimine tarefas repetitivas com fluxos instantâneos 24/7.", "price": "Incluso"},
            {"icon": "📊", "name": "Painel de Métricas Claras", "desc": "Acompanhe vendas, leads e desempenho em uma única tela.", "price": "Incluso"},
            {"icon": "🔒", "name": "Segurança & Escalabilidade", "desc": "Infraestrutura moderna pronta para crescer junto com você.", "price": "99.9% uptime"},
        ],
    },
    "oficina_auto": {
        "keywords": ["oficina", "mecânica", "mecanica", "estética automotiva", "lava rápido", "carro", "moto", "auto"],
        "arch": "institucional_servicos",
        "art": "barber_classic",
        "emoji": "🚘",
        "tagline": "Cuidado técnico de alto padrão, diagnóstico transparente e entrega no prazo combinado.",
        "services": [
            {"icon": "🔧", "name": "Revisão Preventiva Completa", "desc": "Checklist de 40 itens com diagnóstico computadorizado.", "price": "Orçamento"},
            {"icon": "✨", "name": "Polimento & Vitrificação", "desc": "Brilho espelhado e proteção cerâmica de longa duração.", "price": "A partir R$ 390"},
            {"icon": "🧼", "name": "Higienização Interna Detalhada", "desc": "Limpeza profunda de bancos, teto e ar-condicionado.", "price": "A partir R$ 180"},
        ],
    },
    "petshop_banho": {
        "keywords": ["petshop", "pet shop", "pet", "banho e tosa", "tosa", "veterinário", "veterinario", "cachorro", "gato"],
        "arch": "institucional_servicos",
        "art": "organico_natural",
        "emoji": "🐾",
        "tagline": "Cuidado, carinho e higiene profissional para o seu pet sair cheiroso, feliz e seguro.",
        "services": [
            {"icon": "🛁", "name": "Banho & Tosa Higiênica", "desc": "Produtos hipoalergênicos, secagem silenciosa e cuidado extremo.", "price": "A partir R$ 55"},
            {"icon": "✂️", "name": "Tosa na Tesoura / Raça", "desc": "Acabamento impecável respeitando o padrão e conforto do seu pet.", "price": "A partir R$ 85"},
            {"icon": "🚐", "name": "Táxi Dog Busca e Entrega", "desc": "Conforto e praticidade buscando seu pet em casa com horário marcado.", "price": "Consulte"},
        ],
    },
    "assistencia_celular": {
        "keywords": ["assistência", "assistencia", "celular", "iphone", "tela", "conserto", "manutenção", "informática", "notebook"],
        "arch": "institucional_servicos",
        "art": "cyber_futurista",
        "emoji": "📱",
        "tagline": "Reparo rápido com peças de alta qualidade, orçamento transparente e garantia no serviço.",
        "services": [
            {"icon": "📲", "name": "Troca de Tela & Vidro", "desc": "Reparo expresso em até 1 hora com teste completo de touch e cores.", "price": "Orçamento"},
            {"icon": "🔋", "name": "Troca de Bateria", "desc": "Recupere a autonomia original do seu aparelho com garantia.", "price": "A partir R$ 120"},
            {"icon": "🛠️", "name": "Diagnóstico & Placa", "desc": "Análise técnica avançada para aparelhos molhados ou sem ligar.", "price": "Grátis"},
        ],
    },
    "estetica_unhas_cilios": {
        "keywords": ["cílios", "cilios", "unha", "unhas", "nail", "designer", "sobrancelha", "lash", "micropigmentação", "estética", "estetica", "botox", "pele"],
        "arch": "institucional_servicos",
        "art": "pastel_doceria",
        "emoji": "💅",
        "has_before_after": True,
        "tagline": "Realce sua beleza natural com técnicas modernas, materiais premium e atendimento exclusivo.",
        "services": [
            {"icon": "✨", "name": "Extensão de Cílios (Volume)", "desc": "Olhar marcante, leve e duradouro personalizado para o formato dos seus olhos.", "price": "R$ 130,00"},
            {"icon": "💅", "name": "Alongamento em Gel / Fibra", "desc": "Acabamento fino, natural e altíssima durabilidade.", "price": "R$ 140,00"},
            {"icon": "🌿", "name": "Design de Sobrancelhas + Henna", "desc": "Mapeamento facial para simetria perfeita.", "price": "R$ 45,00"},
        ],
    },
    "fotografo_video": {
        "keywords": ["fotógrafo", "fotografo", "fotografia", "ensaio", "filmmaker", "vídeo", "video", "drone", "audiovisual"],
        "arch": "portfolio_criativo",
        "art": "luxo_editorial",
        "emoji": "📸",
        "tagline": "Imagens cinematográficas que eternizam momentos e elevam o posicionamento da sua marca.",
        "gallery": [
            {"title": "Ensaio Editorial & Retratos", "category": "Retratos", "desc": "Direção leve, iluminação natural e tratamento de cor autoral.", "emoji": "📸"},
            {"title": "Cobertura de Eventos", "category": "Eventos", "desc": "Registro espontâneo e entrega rápida em galeria digital.", "emoji": "🎬"},
            {"title": "Conteúdo Comercial para Marcas", "category": "Comercial", "desc": "Fotos e vídeos verticais pensados para vender no Instagram.", "emoji": "✨"},
        ],
    },
    "eventos_convites": {
        "keywords": ["convite", "aniversário", "aniversario", "casamento", "15 anos", "festa", "formatura", "chá revelação", "evento"],
        "arch": "convite_evento",
        "art": "luxo_editorial",
        "emoji": "🎉",
        "tagline": "Será uma alegria imensa compartilhar este momento tão especial com você!",
    },
    "reformas_servicos": {
        "keywords": ["reforma", "eletricista", "pintor", "ar condicionado", "marcenaria", "pedreiro", "encanador", "energia solar", "móveis planejados"],
        "arch": "institucional_servicos",
        "art": "corporativo_premium",
        "emoji": "🏗️",
        "has_before_after": True,
        "tagline": "Execução limpa, cumprimento rigoroso de prazo e acabamento de alto padrão.",
        "services": [
            {"icon": "📐", "name": "Visita Técnica & Orçamento", "desc": "Levantamento detalhado sem surpresas no valor final.", "price": "Agende"},
            {"icon": "🔨", "name": "Execução Completa", "desc": "Equipe qualificada, organização no local e materiais de primeira.", "price": "Sob medida"},
            {"icon": "🛡️", "name": "Garantia do Serviço", "desc": "Compromisso real com sua tranquilidade após a entrega.", "price": "Incluso"},
        ],
    },
    "suplementos_fit": {
        "keywords": ["suplemento", "suplementos", "whey", "creatina", "pré-treino", "pre-treino", "vitamina", "nutrição esportiva"],
        "arch": "catalogo_loja",
        "art": "neon_dark",
        "emoji": "⚡",
        "menu_layout": "grade_visual",
        "tagline": "Suplementos 100% originais com entrega rápida no mesmo dia e preços imbatíveis.",
        "items": [
            {"name": "Whey Protein Concentrado 900g", "category": "Proteínas", "desc": "24g de proteína por dose, alta dissolução e sabores incríveis.", "price": "R$ 119,90", "old_price": "R$ 139,90", "tags": ["Mais Pedido", "Promoção"], "featured": True, "variants": [{"name": "Chocolate Belga", "price": 119.9}, {"name": "Baunilha", "price": 119.9}, {"name": "Morango", "price": 119.9}]},
            {"name": "Creatina Monohidratada 300g", "category": "Performance", "desc": "100% pura com selo de qualidade para força e explosão muscular.", "price": "R$ 79,90", "tags": ["Mais Pedido"], "featured": True},
            {"name": "Pré-Treino Nitro 300g", "category": "Energia", "desc": "Foco extremo, beta-alanina e energia limpa para treinos intensos.", "price": "R$ 89,90", "tags": ["Novo"]},
        ],
    },
    "geral_negocios": {
        "keywords": [],
        "arch": "institucional_servicos",
        "art": "glass_moderno",
        "emoji": "✨",
        "tagline": "Soluções sob medida com padrão profissional, agilidade e atendimento direto pelo WhatsApp.",
        "services": [
            {"icon": "⚡", "name": "Atendimento Ágil", "desc": "Resposta rápida e acompanhamento dedicado do começo ao fim.", "price": "Sob medida"},
            {"icon": "💎", "name": "Padrão Premium", "desc": "Cuidado com cada detalhe para superar suas expectativas.", "price": "Garantido"},
            {"icon": "📲", "name": "Orçamento Sem Burocracia", "desc": "Fale direto no WhatsApp e receba sua proposta em minutos.", "price": "Grátis"},
        ],
    },
}


def detect_skills_from_text(prompt: str, explicit_skills: List[str] = None) -> Dict[str, Any]:
    """Seleciona automaticamente a combinação ideal de Skills nas 4 camadas."""
    text = (prompt or "").lower()
    explicit = [str(s).lower().strip() for s in (explicit_skills or [])]

    # 1. Nicho
    chosen_niche = "geral_negocios"
    for nk, ndata in NICHE_SKILLS.items():
        if nk in explicit or any(_matches_kw(text, kw) for kw in ndata["keywords"]):
            chosen_niche = nk
            break
    niche_cfg = NICHE_SKILLS[chosen_niche]

    # 2. Arquitetura (não rebaixa nichos de delivery/catálogo/portfólio/convite só pela palavra genérica "site")
    chosen_arch = niche_cfg["arch"]
    for ak, adata in ARCHITECTURE_SKILLS.items():
        if ak in explicit:
            chosen_arch = ak
            break
        if ak == "institucional_servicos" and chosen_arch != "institucional_servicos":
            if any(_matches_kw(text, kw) for kw in ("institucional", "empresa", "escritório", "escritorio")):
                chosen_arch = ak
                break
            continue
        if any(_matches_kw(text, kw) for kw in adata["keywords"]):
            chosen_arch = ak
            break

    # 3. Direção de Arte
    chosen_art = niche_cfg["art"]
    for art_k, kws in ART_SKILLS.items():
        if art_k in explicit or any(_matches_kw(text, kw) for kw in kws):
            chosen_art = art_k
            break

    # 4. Interatividade (múltiplas skills combináveis!)
    interactions = ["motion_premium"]
    if chosen_arch in ("cardapio_delivery", "catalogo_loja"):
        interactions.append("carrinho_whatsapp_pro")
    if chosen_arch == "dashboard_analytics":
        interactions.append("graficos_borg_evil")
    if any(_matches_kw(text, w) for w in ("agendar", "agendamento", "horário", "horario", "reserva", "barbearia", "clínica", "clinica")):
        interactions.append("agendamento_whatsapp")
    if any(_matches_kw(text, w) for w in ("som", "sonoro", "cobra", "efeito sonoro")):
        interactions.append("micro_sons_cobra")
    for ik in INTERACTION_SKILLS:
        if ik in explicit and ik not in interactions:
            interactions.append(ik)

    return {
        "architecture": chosen_arch,
        "niche": chosen_niche,
        "art_style": chosen_art,
        "interactions": interactions,
    }


def hydrate_blueprint(raw_args: Dict[str, Any], prompt_hint: str = "") -> Dict[str, Any]:
    """
    Combina as 4 camadas de Skills com o JSON gerado pelo Qwen 3B,
    garantindo um Blueprint 100% completo, rico e sem nenhum esqueleto vazio.
    """
    explicit_skills = raw_args.get("skills") if isinstance(raw_args.get("skills"), list) else []
    detected = detect_skills_from_text(
        f"{prompt_hint} {raw_args.get('name', '')} {raw_args.get('type', '')} {raw_args.get('niche', '')}",
        explicit_skills,
    )

    arch_key = str(raw_args.get("architecture") or detected["architecture"])
    if arch_key not in ARCHITECTURE_SKILLS:
        # Mapeia tipos curtos como "cardapio", "site", "landing", "dashboard", "catalogo", "biolink", "portfolio"
        short_map = {
            "cardapio": "cardapio_delivery",
            "catalogo": "catalogo_loja",
            "loja": "catalogo_loja",
            "landing": "landing_vendas",
            "site": "institucional_servicos",
            "portfolio": "portfolio_criativo",
            "dashboard": "dashboard_analytics",
            "biolink": "biolink_pro",
        }
        arch_key = short_map.get(str(raw_args.get("type") or "").lower(), detected["architecture"])

    niche_key = str(raw_args.get("niche") or detected["niche"])
    if niche_key not in NICHE_SKILLS:
        niche_key = detected["niche"]

    art_key = str(raw_args.get("art_style") or detected["art_style"])
    arch = ARCHITECTURE_SKILLS[arch_key]
    niche = NICHE_SKILLS[niche_key]
    interactions = detected["interactions"]

    name = str(raw_args.get("name") or "Minha Marca").strip()
    tagline = str(raw_args.get("tagline") or niche.get("tagline") or "Qualidade e atendimento direto no WhatsApp.").strip()
    description = str(raw_args.get("description") or tagline).strip()
    whatsapp = str(raw_args.get("whatsapp") or "").strip()

    theme_in = raw_args.get("theme") if isinstance(raw_args.get("theme"), dict) else {}
    theme = dict(theme_in)
    if raw_args.get("primary_color"):
        theme["primary_color"] = raw_args["primary_color"]
    if raw_args.get("secondary_color"):
        theme["secondary_color"] = raw_args["secondary_color"]
    if raw_args.get("bg_color"):
        theme["bg_color"] = raw_args["bg_color"]
    if raw_args.get("mode"):
        theme["mode"] = raw_args["mode"]
    if raw_args.get("font_pair"):
        theme["font_pair"] = raw_args["font_pair"]
    if raw_args.get("background_fx"):
        theme["background_fx"] = raw_args["background_fx"]
    if raw_args.get("animation"):
        theme["animation"] = raw_args["animation"]
    if raw_args.get("design_engine"):
        theme["design_engine"] = raw_args["design_engine"]
    if raw_args.get("theme_toggle") is not None:
        theme["theme_toggle"] = bool(raw_args["theme_toggle"])
    if raw_args.get("sound_fx") is not None:
        theme["sound_fx"] = bool(raw_args["sound_fx"])
    elif "micro_sons_cobra" in interactions:
        theme["sound_fx"] = True

    # Itens / Serviços (usa os enviados pelo Qwen; se vazios, usa os ricos do nicho)
    items = raw_args.get("items") if isinstance(raw_args.get("items"), list) and raw_args.get("items") else niche.get("items") or []
    services = raw_args.get("services") if isinstance(raw_args.get("services"), list) and raw_args.get("services") else niche.get("services") or [
        {"icon": "⚡", "name": "Atendimento Personalizado", "desc": f"Cuidamos de cada detalhe na {name} para garantir a melhor experiência.", "price": "Consulte"},
        {"icon": "💎", "name": "Qualidade Superior", "desc": "Padrão profissional reconhecido e aprovado pelos clientes.", "price": "Garantido"},
        {"icon": "📲", "name": "Agilidade no WhatsApp", "desc": "Tire dúvidas, peça ou agende em poucos segundos pelo celular.", "price": "Rápido"},
    ]
    testimonials = raw_args.get("testimonials") if isinstance(raw_args.get("testimonials"), list) and raw_args.get("testimonials") else niche.get("testimonials") or [
        {"author": "Ana Paula", "role": "Cliente verificada", "text": f"Experiência excelente com a {name}! Qualidade impecável e entrega super rápida.", "stars": 5},
        {"author": "Carlos Eduardo", "role": "Avaliação Google", "text": "Atendimento atencioso no WhatsApp e resultado acima do esperado. Recomendo!", "stars": 5},
        {"author": "Juliana Mendes", "role": "Cliente recorrente", "text": "Virei cliente fiel. Dá para sentir o cuidado em cada detalhe.", "stars": 5},
    ]
    faqs = raw_args.get("faq") if isinstance(raw_args.get("faq"), list) and raw_args.get("faq") else [
        {"q": "Como faço para solicitar ou agendar?", "a": "Basta clicar em qualquer botão do WhatsApp aqui na página que nossa equipe responde rapidinho."},
        {"q": "Quais formas de pagamento são aceitas?", "a": "Aceitamos Pix, cartões de crédito, débito e pagamento facilitado conforme o serviço."},
        {"q": "Qual o prazo de entrega ou atendimento?", "a": "Trabalhamos com agilidade e transparência — combinamos o horário exato direto com você."},
    ]

    # Monta lista de seções completas caso o Qwen não tenha especificado cada seção manualmente
    sections = raw_args.get("sections") if isinstance(raw_args.get("sections"), list) and raw_args.get("sections") else []
    if not sections:
        hero_block = str(raw_args.get("hero_style") or arch["hero"])
        menu_layout = str(raw_args.get("menu_layout") or niche.get("menu_layout") or "lista_ifood")
        sections = _build_default_sections(
            arch_key=arch_key,
            hero_block=hero_block,
            name=name,
            tagline=tagline,
            niche=niche,
            items=items,
            services=services,
            testimonials=testimonials,
            faqs=faqs,
            raw_args=raw_args,
            menu_layout=menu_layout,
        )

    # Se for area_vip sem pin definido, define PIN padrão 1234
    pin_code = str(raw_args.get("pin_code") or ("1234" if arch_key == "area_vip" else "")).strip()

    return {
        "name": name,
        "type": arch["type"],
        "architecture": arch_key,
        "niche": niche_key,
        "art_style": art_key,
        "skills": [arch_key, niche_key, art_key, *interactions],
        "tagline": tagline,
        "description": description,
        "whatsapp": whatsapp,
        "pix_key": str(raw_args.get("pix_key") or "").strip(),
        "open_hours": str(raw_args.get("open_hours") or raw_args.get("hours") or "").strip(),
        "neighborhood_fees": raw_args.get("neighborhood_fees") if isinstance(raw_args.get("neighborhood_fees"), list) else [],
        "loyalty_goal": int(raw_args.get("loyalty_goal") or 0),
        "pin_code": pin_code,
        "multi_tab": bool(raw_args.get("multi_tab", False)),
        "theme": theme,
        "navigation": {
            "enabled": arch["nav_style"] != "none",
            "style": arch["nav_style"],
            "announcement": str(raw_args.get("announcement") or ""),
        },
        "items": items,
        "sections": sections,
        "footer": {
            "enabled": True,
            "style": "footer_store" if arch["type"] in ("cardapio", "catalogo") else ("footer_minimal" if arch["type"] == "biolink" else "footer_multi"),
        },
        "seo": {
            "title": str(raw_args.get("seo_title") or f"{name} • Oficial"),
            "description": str(raw_args.get("seo_description") or tagline),
        },
        "link": {
            "repo_name": str(raw_args.get("custom_link") or raw_args.get("repo_name") or ""),
        },
    }


def _build_default_sections(
    arch_key: str,
    hero_block: str,
    name: str,
    tagline: str,
    niche: Dict[str, Any],
    items: List[Dict[str, Any]],
    services: List[Dict[str, Any]],
    testimonials: List[Dict[str, Any]],
    faqs: List[Dict[str, Any]],
    raw_args: Dict[str, Any],
    menu_layout: str,
) -> List[Dict[str, Any]]:
    emoji = niche.get("emoji", "✨")
    hero_data = {
        "badge": str(raw_args.get("badge") or f"{emoji} {name}"),
        "headline": str(raw_args.get("headline") or name),
        "subheadline": tagline,
        "emoji": emoji,
        "address": str(raw_args.get("address") or "Atendimento local e delivery na região"),
        "hours": str(raw_args.get("hours") or "Aberto hoje • Confira horários"),
    }

    if arch_key == "convite_evento":
        return [
            {"block": "hero_editorial", "data": {**hero_data, "cta_primary": "Confirmar Presença", "cta_primary_href": "#convite"}},
            {
                "block": "event_invite",
                "data": {
                    "title": str(raw_args.get("invite_title") or "Você é nosso convidado especial!"),
                    "event_date": str(raw_args.get("event_date") or ""),
                    "date_display": str(raw_args.get("date_display") or raw_args.get("hours") or "Sábado • 19h30"),
                    "location": str(raw_args.get("location") or raw_args.get("address") or "Local do Evento"),
                    "dress_code": str(raw_args.get("dress_code") or "Traje Esporte Fino"),
                    "gift_info": str(raw_args.get("gift_info") or "Sua presença é o nosso maior presente!"),
                },
            },
            {"block": "event_gifts_pix", "data": {"pix_key": str(raw_args.get("pix_key") or "")}},
        ]

    if arch_key == "proposta_comercial":
        return [
            {"block": "hero_editorial", "data": {**hero_data, "badge": "Proposta Comercial", "cta_primary": "Ver Investimento", "cta_primary_href": "#proposta"}},
            {
                "block": "proposal_block",
                "data": {
                    "client_name": str(raw_args.get("client_name") or name),
                    "price": str(raw_args.get("price") or "R$ 297,00"),
                    "recurring": str(raw_args.get("recurring") or "Pagamento único • Sem mensalidade obrigatória"),
                    "deadline": str(raw_args.get("deadline") or "Entrega em até 48 horas"),
                    "demo_url": str(raw_args.get("demo_url") or ""),
                    "deliverables": raw_args.get("deliverables") if isinstance(raw_args.get("deliverables"), list) else None,
                },
            },
            {"block": "trust_badges", "data": {}},
            {"block": "faq_accordion", "data": {"items": faqs}},
        ]

    if arch_key in ("cardapio_delivery", "catalogo_loja"):
        secs = [{"block": hero_block, "data": hero_data}]
        if raw_args.get("coupon_code") or arch_key == "catalogo_loja":
            secs.append({"block": "countdown_offer", "data": {"coupon_code": str(raw_args.get("coupon_code") or "PRIMEIRA10")}})
        menu_data = {
            "layout": menu_layout,
            "title": "Nosso Catálogo" if arch_key == "catalogo_loja" else "Cardápio Digital",
            "delivery_fee": float(raw_args.get("delivery_fee", 6.0 if arch_key == "cardapio_delivery" else 0.0)),
            "min_order": float(raw_args.get("min_order", 0.0)),
            "eta": str(raw_args.get("eta") or ("Envio rápido" if arch_key == "catalogo_loja" else "30–45 min")),
            "items": items or NICHE_SKILLS["hamburgueria"]["items"],
        }
        if raw_args.get("pix_key"):
            menu_data["pix_key"] = str(raw_args.get("pix_key"))
        if raw_args.get("open_hours"):
            menu_data["open_hours"] = str(raw_args.get("open_hours"))
        if isinstance(raw_args.get("neighborhood_fees"), list) and raw_args.get("neighborhood_fees"):
            menu_data["neighborhood_fees"] = raw_args.get("neighborhood_fees")
        if raw_args.get("loyalty_goal"):
            menu_data["loyalty_goal"] = int(raw_args.get("loyalty_goal"))
        secs.extend([
            {"block": "menu_pro", "data": menu_data},
            {"block": "google_reviews", "data": {"score": "4.9", "total": "320+ clientes satisfeitos"}},
            {"block": "testimonials", "data": {"items": testimonials}},
            {"block": "location_hours", "data": {"address": hero_data["address"]}},
        ])
        return secs

    if arch_key == "dashboard_analytics":
        return [
            {"block": "hero_bento", "data": {**hero_data, "cta_primary": "Ver Indicadores", "cta_primary_href": "#indicadores"}},
            {"block": "kpi_cards", "data": {"title": "Visão Geral do Mês"}},
            {"block": "charts_section", "data": {"title": "Performance & Origem"}},
            {"block": "data_table", "data": {"title": "Últimos Lançamentos"}},
            {"block": "activity_feed", "data": {"title": "Feed de Operações"}},
        ]

    if arch_key == "monte_seu":
        return [
            {"block": hero_block, "data": {**hero_data, "cta_primary": "Montar Agora"}},
            {"block": "build_your_own", "data": {"steps": raw_args.get("steps")}},
            {"block": "menu_pro", "data": {"title": "Prontos & Bebidas", "layout": menu_layout, "items": items or NICHE_SKILLS["acai_sorveteria"]["items"]}},
            {"block": "google_reviews", "data": {"score": "4.9", "total": "280+ pedidos avaliados"}},
            {"block": "location_hours", "data": {"address": hero_data["address"]}},
        ]

    if arch_key == "catalogo_comparador":
        return [
            {"block": hero_block, "data": {**hero_data, "cta_primary": "Explorar Opções", "cta_primary_href": "#catalogo-avancado"}},
            {"block": "catalog_filter_compare", "data": {"items": raw_args.get("compare_items")}},
            {"block": "live_calculator", "data": {"calc_mode": "installments", "title": "Simule as Parcelas"}},
            {"block": "testimonials", "data": {"items": testimonials}},
            {"block": "location_hours", "data": {"address": hero_data["address"]}},
        ]

    if arch_key == "quiz_funil":
        return [
            {"block": hero_block, "data": {**hero_data, "cta_primary": "Começar Diagnóstico", "cta_primary_href": "#quiz"}},
            {"block": "interactive_quiz", "data": {"questions": raw_args.get("questions")}},
            {"block": "testimonials", "data": {"items": testimonials}},
            {"block": "faq_accordion", "data": {"items": faqs}},
            {"block": "cta_banner", "data": {"title": f"Pronto para começar com {name}?"}},
        ]

    if arch_key == "simulador_calc":
        return [
            {"block": hero_block, "data": {**hero_data, "cta_primary": "Simular Agora", "cta_primary_href": "#simulador"}},
            {"block": "live_calculator", "data": {"calc_mode": raw_args.get("calc_mode") or "area"}},
            {"block": "services_grid", "data": {"items": services}},
            {"block": "testimonials", "data": {"items": testimonials}},
            {"block": "location_hours", "data": {"address": hero_data["address"]}},
        ]

    if arch_key == "blog_portal":
        return [
            {"block": hero_block, "data": {**hero_data, "cta_primary": "Ler Artigos", "cta_primary_href": "#blog"}},
            {"block": "blog_articles", "data": {"posts": raw_args.get("posts")}},
            {"block": "timeline_story", "data": {}},
            {"block": "cta_banner", "data": {"title": f"Fale direto com {name}"}},
            {"block": "location_hours", "data": {"address": hero_data["address"]}},
        ]

    if arch_key == "recibo_orcamento":
        return [
            {"block": hero_block, "data": {**hero_data, "cta_primary": "Preencher Documento", "cta_primary_href": "#recibo"}},
            {"block": "receipt_builder", "data": {"doc_title": raw_args.get("doc_title") or "Orçamento / Recibo Oficial"}},
        ]

    if arch_key == "area_vip":
        return [
            {"block": hero_block, "data": {**hero_data, "cta_primary": "Ver Catálogo VIP"}},
            {"block": "menu_pro", "data": {"title": "Tabela Exclusiva VIP / Atacado", "layout": "grade_visual", "items": items or NICHE_SKILLS["moda_varejo"]["items"]}},
            {"block": "location_hours", "data": {"address": hero_data["address"]}},
        ]

    if arch_key == "biolink_pro":
        wa_digits = re.sub(r"\D+", "", str(raw_args.get("whatsapp") or ""))
        if wa_digits and not wa_digits.startswith("55") and len(wa_digits) in (10, 11):
            wa_digits = "55" + wa_digits
        wa_link = f"https://wa.me/{wa_digits}" if wa_digits else "https://wa.me/?text=Ol%C3%A1!%20Vim%20pelo%20link%20da%20bio."
        links = raw_args.get("links") if isinstance(raw_args.get("links"), list) and raw_args.get("links") else [
            {"icon": "📲", "label": "Falar no WhatsApp", "sub": "Atendimento rápido agora", "href": wa_link, "highlight": True},
            {"icon": "⭐", "label": "Ver Portfólio & Serviços", "sub": "Conheça nosso trabalho", "href": wa_link},
            {"icon": "📍", "label": "Como Chegar / Localização", "sub": "Abrir rota no Google Maps", "href": "https://maps.google.com"},
            {"icon": "📸", "label": "Seguir no Instagram", "sub": "Bastidores e novidades", "href": "https://instagram.com"},
        ]
        return [
            {"block": "hero_biolink", "data": hero_data},
            {"block": "biolink_links", "data": {"links": links}},
            {"block": "biolink_media", "data": {"pix_key": raw_args.get("pix_key") or ""}},
        ]

    if arch_key == "portfolio_criativo":
        gallery = raw_args.get("gallery") if isinstance(raw_args.get("gallery"), list) else niche.get("gallery") or [
            {"title": "Projeto Identidade Premium", "category": "Design", "desc": "Posicionamento visual completo com foco em conversão.", "emoji": "🎨"},
            {"title": "Experiência Digital Interativa", "category": "Web", "desc": "Interface responsiva, rápida e animada em todos os dispositivos.", "emoji": "💻"},
            {"title": "Campanha de Lançamento", "category": "Estratégia", "desc": "Conteúdo visual de alto impacto que gerou recorde de vendas.", "emoji": "🚀"},
        ]
        return [
            {"block": hero_block, "data": hero_data},
            {"block": "logo_marquee", "data": {}},
            {"block": "gallery_lightbox_video", "data": {"items": gallery, "video_url": raw_args.get("video_url") or ""}},
            {"block": "timeline_story", "data": {}},
            {"block": "testimonials", "data": {"items": testimonials}},
            {"block": "cta_banner", "data": {"title": f"Vamos criar seu próximo projeto com {name}?"}},
        ]

    if arch_key == "landing_vendas":
        plans = raw_args.get("plans") if isinstance(raw_args.get("plans"), list) else niche.get("plans") or [
            {"name": "Inicial", "price": "R$ 97/mês", "annual_price": "R$ 77/mês", "desc": "Ideal para começar com o pé direito.", "features": ["Acesso completo à estrutura", "Suporte pelo WhatsApp", "Atualizações mensais"]},
            {"name": "Profissional", "price": "R$ 197/mês", "annual_price": "R$ 157/mês", "desc": "O preferido de quem busca escala rápida.", "popular": True, "features": ["Tudo do plano Inicial", "Atendimento prioritário", "Personalização avançada", "Relatórios de resultado"]},
            {"name": "Sob Medida", "price": "Consulte", "desc": "Projeto exclusivo para operações maiores.", "features": ["Dedicação exclusiva", "Integrações avançadas", "Consultoria estratégica"]},
        ]
        return [
            {"block": hero_block, "data": hero_data},
            {"block": "logo_marquee", "data": {}},
            {
                "block": "bento_grid",
                "data": {
                    "cards": [
                        {"icon": "⚡", "tag": "Velocidade", "title": "Resultado Sem Complicação", "desc": "Método direto ao ponto pensado para gerar retorno real desde a primeira semana."},
                        {"icon": "🎯", "tag": "Precisão", "title": "Sob Medida para Você", "desc": f"Na {name}, cada detalhe é adaptado à sua necessidade real."},
                        {"icon": "🛡️", "tag": "Confiança", "title": "Suporte Próximo", "desc": "Atendimento humano pelo WhatsApp sempre que você precisar."},
                        {"icon": "📈", "tag": "Crescimento", "title": "Estrutura Pronta para Escalar", "desc": "Construído com as melhores práticas para destacar sua marca da concorrência."},
                    ]
                },
            },
            {
                "block": "how_it_works",
                "data": {
                    "steps": [
                        {"title": "Você chama no WhatsApp", "desc": "Conta rapidamente o que precisa sem formulários demorados."},
                        {"title": "Montamos a solução ideal", "desc": "Definimos tudo com transparência, prazo claro e padrão premium."},
                        {"title": "Entrega & Acompanhamento", "desc": "Você recebe tudo pronto para usar e conta com nosso suporte."},
                    ]
                },
            },
            {
                "block": "comparison",
                "data": {
                    "left_title": "Soluções Genéricas",
                    "left_items": ["Atendimento demorado e robótico", "Entrega sem personalização", "Falta de suporte depois da venda"],
                    "right_title": f"Com {name}",
                    "right_items": ["Atendimento direto e ágil no WhatsApp", "Visual e entrega de alto padrão", "Acompanhamento próximo do início ao fim"],
                },
            },
            {"block": "pricing_table", "data": {"plans": plans}},
            {"block": "testimonials", "data": {"items": testimonials}},
            {"block": "faq_accordion", "data": {"items": faqs}},
            {"block": "cta_banner", "data": {"title": f"Garanta sua vaga com {name} agora mesmo"}},
        ]

    # Default: institucional_servicos
    plans = raw_args.get("plans") if isinstance(raw_args.get("plans"), list) else niche.get("plans")
    secs = [
        {"block": hero_block, "data": hero_data},
        {"block": "trust_badges", "data": {}},
        {"block": "services_grid", "data": {"items": services}},
    ]
    if niche.get("has_before_after") or raw_args.get("before_after"):
        secs.append({"block": "before_after", "data": {}})
    secs.append({"block": "about_story", "data": {"story": tagline}})
    if plans:
        secs.append({"block": "pricing_table", "data": {"plans": plans}})
    secs.extend([
        {"block": "booking_pro", "data": {"services": [s.get("name", "Atendimento") for s in services if isinstance(s, dict)]}},
        {"block": "testimonials", "data": {"items": testimonials}},
        {"block": "faq_accordion", "data": {"items": faqs}},
        {"block": "location_hours", "data": {"address": hero_data["address"]}},
    ])
    return secs


def get_catalog_summary() -> Dict[str, Any]:
    """Resumo enxuto do catálogo do Studio para API e contexto do Qwen."""
    from studio.blocks import ALL_BLOCKS
    from studio.design_system import ART_PRESETS, FONT_PAIRS
    from studio.effects import AVAILABLE_ANIMATIONS, AVAILABLE_BACKGROUNDS

    return {
        "architectures": list(ARCHITECTURE_SKILLS.keys()),
        "niches": list(NICHE_SKILLS.keys()),
        "art_styles": list(ART_PRESETS.keys()),
        "design_engines": ["default", "neobrutalism", "glass3d", "editorial_luxo", "cyber_hud"],
        "interactions": list(INTERACTION_SKILLS.keys()),
        "backgrounds": list(AVAILABLE_BACKGROUNDS),
        "animations": list(AVAILABLE_ANIMATIONS),
        "font_pairs": list(FONT_PAIRS.keys()),
        "menu_layouts": ["lista_ifood", "grade_visual", "carrossel_destaques", "editorial_fino"],
        "blocks": ALL_BLOCKS,
    }
