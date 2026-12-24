#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - Bloco Dedicado de Cardápio Digital & Catálogo Pro
Recursos:
- Categorias fixas (sticky) + Submenus/Subcategorias dinâmicas
- 4 Layouts de card: lista_ifood, grade_visual, carrossel_destaques, editorial_fino
- Busca instantânea por nome/descrição + filtros rápidos (Mais pedido, Promoção, Vegano)
- Modal completo de produto: variações/tamanhos, adicionais pagos, quantidade, observação
- Carrinho Flutuante Pro: Delivery vs Retirada, taxa de entrega, Pix/Cartão/Dinheiro+troco,
  endereço e envio 100% formatado direto no WhatsApp
- Adaptável tanto para Cardápio/Delivery quanto para Catálogo de Loja
"""

import html
import json
import re
from typing import Any, Dict, List, Tuple


def _parse_brl(price_str: Any) -> float:
    if isinstance(price_str, (int, float)):
        return float(price_str)
    s = str(price_str or "0")
    m = re.search(r"(\d+[.,]?\d*)", s.replace(".", "").replace(",", ".") if "," in s else s)
    if not m:
        return 0.0
    try:
        return float(m.group(1))
    except ValueError:
        return 0.0


def _pick_emoji(item: Dict[str, Any], is_catalog: bool) -> str:
    if item.get("emoji"):
        return str(item["emoji"])
    text = f"{item.get('name', '')} {item.get('category', '')}".lower()
    mapping = [
        ("pizza", "🍕"), ("burger", "🍔"), ("hambúr", "🍔"), ("hambur", "🍔"), ("smash", "🍔"),
        ("x-", "🍔"), ("bacon", "🥓"), ("batata", "🍟"), ("porç", "🍟"), ("frita", "🍟"),
        ("açaí", "🍨"), ("acai", "🍨"), ("sorvet", "🍦"), ("milk", "🥤"), ("shake", "🥤"),
        ("suco", "🧃"), ("refri", "🥤"), ("coca", "🥤"), ("água", "💧"), ("cervej", "🍺"),
        ("chopp", "🍺"), ("drink", "🍹"), ("café", "☕"), ("cafe", "☕"), ("cappuccino", "☕"),
        ("bolo", "🍰"), ("doce", "🧁"), ("brownie", "🍫"), ("pudim", "🍮"), ("sobremesa", "🍰"),
        ("sushi", "🍣"), ("temaki", "🍙"), ("sashimi", "🍣"), ("hot", "🍱"), ("combo", "🍱"),
        ("salada", "🥗"), ("fit", "🥗"), ("vegano", "🌱"), ("massa", "🍝"), ("macarr", "🍝"),
        ("esfiha", "🥟"), ("pastel", "🥟"), ("coxinha", "🍗"), ("frango", "🍗"), ("carne", "🥩"),
        ("camisa", "👕"), ("vestido", "👗"), ("tênis", "👟"), ("tenis", "👟"), ("bolsa", "👜"),
        ("relógio", "⌚"), ("óculos", "🕶️"), ("perfume", "✨"), ("fone", "🎧"), ("celular", "📱"),
    ]
    for key, emo in mapping:
        if key in text:
            return emo
    return "🛍️" if is_catalog else "🍽️"


def render_menu_pro(
    data: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
    section_index: int = 0,
) -> Tuple[str, str, str]:
    is_catalog = str(blueprint.get("type") or "").lower() in ("catalogo", "loja")
    layout = str(data.get("layout") or "lista_ifood").lower()
    if layout not in ("lista_ifood", "grade_visual", "carrossel_destaques", "editorial_fino"):
        layout = "lista_ifood"

    title = html.escape(str(data.get("title") or ("Nosso Catálogo" if is_catalog else "Nosso Cardápio")))
    subtitle = html.escape(str(data.get("subtitle") or ("Escolha os produtos e finalize direto no WhatsApp" if is_catalog else "Escolha seus favoritos, personalize e envie o pedido no WhatsApp")))
    delivery_fee = float(data.get("delivery_fee", 6.0 if not is_catalog else 0.0))
    min_order = float(data.get("min_order", 0.0))
    eta = html.escape(str(data.get("eta") or ("Envio rápido" if is_catalog else "30–45 min")))
    store_open = bool(data.get("is_open", True))

    raw_items = data.get("items") or blueprint.get("items") or []
    normalized_items: List[Dict[str, Any]] = []
    categories_order: List[str] = []
    subcats_by_cat: Dict[str, List[str]] = {}

    for idx, it in enumerate(raw_items):
        if not isinstance(it, dict):
            continue
        cat = str(it.get("category") or ("Produtos" if is_catalog else "Destaques")).strip()
        sub = str(it.get("subcategory") or "").strip()
        if cat not in categories_order:
            categories_order.append(cat)
            subcats_by_cat[cat] = []
        if sub and sub not in subcats_by_cat[cat]:
            subcats_by_cat[cat].append(sub)

        price_val = _parse_brl(it.get("price"))
        old_price_val = _parse_brl(it.get("old_price")) if it.get("old_price") else 0.0
        tags = it.get("tags") if isinstance(it.get("tags"), list) else []
        if it.get("badge"):
            badge_str = str(it["badge"]).strip()
            if badge_str and badge_str not in tags:
                tags = [badge_str, *tags]
        if old_price_val > price_val > 0 and "Promoção" not in tags:
            tags = [*tags, "Promoção"]

        variants = []
        if isinstance(it.get("variants"), list):
            for v in it["variants"]:
                if isinstance(v, dict) and v.get("name"):
                    v_price = _parse_brl(v.get("price")) if v.get("price") is not None else price_val
                    variants.append({"name": str(v["name"]), "price": v_price})

        addons = []
        if isinstance(it.get("addons"), list):
            for a in it["addons"]:
                if isinstance(a, dict) and a.get("name"):
                    addons.append({"name": str(a["name"]), "price": _parse_brl(a.get("price"))})

        is_pizza_cat = "pizza" in cat.lower() or "pizza" in str(it.get("name", "")).lower()
        normalized_items.append({
            "id": f"item_{idx}",
            "index": idx + 1,
            "name": str(it.get("name") or f"Item {idx + 1}"),
            "desc": str(it.get("desc") or it.get("description") or ""),
            "price": price_val,
            "old_price": old_price_val,
            "category": cat,
            "subcategory": sub,
            "emoji": _pick_emoji(it, is_catalog),
            "image": str(it.get("image") or ""),
            "tags": [str(t) for t in tags],
            "featured": bool(it.get("featured") or any("mais" in str(t).lower() or "promo" in str(t).lower() or "combo" in str(t).lower() for t in tags)),
            "allow_half": bool(it.get("allow_half", is_pizza_cat)),
            "variants": variants,
            "addons": addons,
        })

    default_coupons = [
        {"code": "PRIMEIRA10", "type": "percent", "value": 10, "label": "10% OFF na primeira compra"},
        {"code": "FRETEGRATIS", "type": "free_shipping", "value": 0, "label": "Entrega Grátis"},
    ]
    coupons = data.get("coupons") if isinstance(data.get("coupons"), list) and data.get("coupons") else default_coupons

    pix_key = str(data.get("pix_key") or blueprint.get("pix_key") or "").strip()
    open_hours = data.get("open_hours") or blueprint.get("open_hours") or None
    neighborhood_fees = data.get("neighborhood_fees") or blueprint.get("neighborhood_fees") or []
    loyalty_goal = int(data.get("loyalty_goal") or blueprint.get("loyalty_goal") or 0)

    # Config JSON seguro para o motor JS client-side
    config_json = json.dumps({
        "storeName": str(blueprint.get("name") or "Loja"),
        "whatsapp": str(blueprint.get("whatsapp") or ""),
        "isCatalog": is_catalog,
        "layout": layout,
        "deliveryFee": delivery_fee,
        "minOrder": min_order,
        "halfRule": str(data.get("half_rule") or "max"),
        "pixKey": pix_key,
        "openHours": open_hours,
        "neighborhoodFees": neighborhood_fees if isinstance(neighborhood_fees, list) else [],
        "loyaltyGoal": loyalty_goal,
        "coupons": coupons,
        "categories": categories_order,
        "subcatsByCat": subcats_by_cat,
        "items": normalized_items,
    }, ensure_ascii=False).replace("</", "<\\/")

    status_pill = (
        '<span class="tag-pill green" id="storeLiveStatusPill">● Aberto agora</span>'
        if store_open
        else '<span class="tag-pill hot" id="storeLiveStatusPill">● Fechado no momento</span>'
    )
    fee_label = "Entrega Grátis" if delivery_fee <= 0 else f"Entrega R$ {delivery_fee:.2f}".replace(".", ",")
    min_label = f" • Mín. R$ {min_order:.2f}".replace(".", ",") if min_order > 0 else ""
    loyalty_html = '<div id="menuLoyaltyCard" class="s-card loyalty-strip" hidden></div>' if loyalty_goal > 0 else ""

    menu_html = f"""
<section class="section menu-pro-section" id="cardapio" data-layout="{layout}">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{"Catálogo Interativo" if is_catalog else "Cardápio Digital Pro"}</span>
      <h2 class="section-title">{title}</h2>
      <p class="section-sub">{subtitle}</p>
      <div class="store-meta-strip">
        {status_pill}
        <span class="meta-chip">⏱ {eta}</span>
        <span class="meta-chip">🛵 {fee_label}{min_label}</span>
      </div>
    </div>
    {loyalty_html}

    <!-- Barra de Busca & Filtros Rápidos -->
    <div class="menu-controls" data-reveal>
      <div class="menu-search-box">
        <span class="search-ico" aria-hidden="true">🔍</span>
        <input type="search" id="menuSearchInput" placeholder="{"Buscar produto, modelo ou cor..." if is_catalog else "Buscar prato, ingrediente ou bebida..."}" autocomplete="off" />
      </div>
      <div class="quick-filter-pills" id="menuQuickFilters">
        <button type="button" class="qf-btn active" data-filter="all">Todos</button>
        <button type="button" class="qf-btn" data-filter="featured">🔥 Mais Pedidos</button>
        <button type="button" class="qf-btn" data-filter="promo">🏷️ Promoções</button>
        <button type="button" class="qf-btn" data-filter="vegano">🌱 Leve / Veg</button>
      </div>
    </div>

    <!-- Carrossel de Destaques (quando há destaques ou layout carrossel_destaques) -->
    <div id="menuFeaturedWrap" class="featured-wrap" hidden>
      <div class="featured-head">
        <h3>🔥 {"Destaques da Vitrine" if is_catalog else "Destaques & Combos"}</h3>
        <span class="muted-hint">Deslize →</span>
      </div>
      <div class="featured-carousel" id="menuFeaturedCarousel"></div>
    </div>

    <!-- Navegação Sticky de Categorias + Submenus -->
    <div class="cat-sticky-bar" id="menuCatBar">
      <div class="cat-pills-scroll" id="menuCatPills"></div>
      <div class="subcat-pills-scroll" id="menuSubcatPills" hidden></div>
    </div>

    <!-- Lista / Grade de Itens -->
    <div id="menuItemsMount" class="menu-groups"></div>
  </div>

  <!-- Barra Flutuante do Carrinho -->
  <button type="button" class="floating-cart-bar" id="floatingCartBtn" hidden>
    <div class="fcb-left">
      <span class="fcb-badge" id="fcbCount">0</span>
      <span class="fcb-text">{"Ver Sacola" if is_catalog else "Ver Meu Pedido"}</span>
    </div>
    <span class="fcb-total" id="fcbTotal">R$ 0,00</span>
  </button>

  <!-- Modal de Produto (Variações, Adicionais e Observação) -->
  <div class="studio-modal-backdrop" id="itemModalBackdrop" aria-hidden="true">
    <div class="studio-modal" role="dialog" aria-modal="true" aria-labelledby="modalItemName">
      <button type="button" class="modal-close-x" id="modalCloseBtn" aria-label="Fechar">✕</button>
      <div class="modal-hero-visual" id="modalItemVisual"></div>
      <div class="modal-scroll-body">
        <div class="modal-title-row">
          <h3 id="modalItemName"></h3>
          <span class="modal-base-price" id="modalItemPrice"></span>
        </div>
        <p class="modal-desc" id="modalItemDesc"></p>

        <div id="modalHalfBox" class="modal-opt-group" hidden>
          <div class="opt-group-head">
            <strong>🍕 Meio-a-Meio (2 sabores)</strong>
            <span class="tag-pill">Opcional</span>
          </div>
          <label class="opt-row">
            <span><input type="checkbox" id="modalHalfToggle" />Quero metade outro sabor</span>
            <small class="muted-hint">Cobra maior valor</small>
          </label>
          <select id="modalHalfSelect" class="modal-select" hidden></select>
        </div>

        <div id="modalVariantsBox" class="modal-opt-group" hidden>
          <div class="opt-group-head">
            <strong>Escolha uma opção</strong>
            <span class="tag-pill">Obrigatório</span>
          </div>
          <div id="modalVariantsList" class="opt-list"></div>
        </div>

        <div id="modalAddonsBox" class="modal-opt-group" hidden>
          <div class="opt-group-head">
            <strong>Adicionais</strong>
            <span class="muted-hint">Opcional</span>
          </div>
          <div id="modalAddonsList" class="opt-list"></div>
        </div>

        <div class="modal-opt-group">
          <label class="opt-label" for="modalItemNote">Observações (opcional)</label>
          <textarea id="modalItemNote" rows="2" placeholder="{"Ex: cor preferida, embrulhar para presente..." if is_catalog else "Ex: sem cebola, carne ao ponto, molho à parte..."}"></textarea>
        </div>
      </div>

      <div class="modal-footer-bar">
        <div class="qty-stepper">
          <button type="button" id="modalQtyMinus">−</button>
          <span id="modalQtyVal">1</span>
          <button type="button" id="modalQtyPlus">+</button>
        </div>
        <button type="button" class="btn btn-primary modal-add-cta" id="modalAddConfirm">
          Adicionar • <span id="modalLiveTotal">R$ 0,00</span>
        </button>
      </div>
    </div>
  </div>

  <!-- Drawer do Carrinho Pro + Cupom + Checkout WhatsApp -->
  <div class="studio-modal-backdrop" id="cartDrawerBackdrop" aria-hidden="true">
    <div class="studio-modal cart-drawer-sheet" role="dialog" aria-modal="true" aria-label="Carrinho">
      <div class="cart-sheet-head">
        <h3>{"Sua Sacola" if is_catalog else "Seu Pedido"}</h3>
        <button type="button" class="modal-close-inline" id="cartCloseBtn">Fechar</button>
      </div>

      <div class="modal-scroll-body">
        <div id="cartItemsList" class="cart-items-list"></div>

        <div class="checkout-card" id="checkoutFormBox">
          <div class="checkout-seg">
            <button type="button" class="seg-btn active" data-delivery="delivery">🛵 Delivery</button>
            <button type="button" class="seg-btn" data-delivery="pickup">🏪 Retirada</button>
          </div>

          <div class="coupon-bar">
            <input type="text" id="chkCouponInput" placeholder="Cupom de desconto (ex: PRIMEIRA10)" />
            <button type="button" id="btnApplyCoupon" class="btn-coupon">Aplicar</button>
          </div>
          <div id="chkCouponFeedback" class="coupon-fb" hidden></div>

          <div class="checkout-fields">
            <input type="text" id="chkName" placeholder="Seu nome" />
            <div id="chkAddressWrap">
              <select id="chkNeighborhood" hidden></select>
              <input type="text" id="chkAddress" placeholder="Endereço completo (Rua, nº, bairro, complemento)" />
            </div>
            <select id="chkPayment">
              <option value="Pix">Pagamento: Pix</option>
              <option value="Cartão na entrega">Pagamento: Cartão (crédito/débito)</option>
              <option value="Dinheiro">Pagamento: Dinheiro</option>
            </select>
            <input type="text" id="chkChange" placeholder="Troco para quanto? (ex: R$ 100)" hidden />
            <div id="chkPixBox" class="pix-checkout-box" hidden>
              <div class="pix-head"><strong>⚡ Pix Copia-e-Cola</strong><span class="tag-pill green">Automático</span></div>
              <img id="chkPixQr" class="pix-qr-img" alt="QR Code Pix" />
              <code id="chkPixPayload" class="pix-code-txt"></code>
              <button type="button" id="btnCopyPixCode" class="btn btn-outline btn-sm full-w">📋 Copiar Código Pix</button>
            </div>
          </div>

          <div class="cart-summary-lines">
            <div class="sum-row"><span>Subtotal</span><strong id="chkSubtotal">R$ 0,00</strong></div>
            <div class="sum-row discount-row" id="chkDiscountRow" hidden><span>Desconto cupom</span><strong id="chkDiscount">- R$ 0,00</strong></div>
            <div class="sum-row" id="chkFeeRow"><span>Taxa de entrega</span><strong id="chkFee">R$ 0,00</strong></div>
            <div class="sum-row total"><span>Total</span><strong id="chkTotal">R$ 0,00</strong></div>
          </div>
        </div>
      </div>

      <div class="modal-footer-bar single">
        <button type="button" class="btn btn-primary full-w" id="btnFinishWhatsapp">
          📲 {"Finalizar Compra no WhatsApp" if is_catalog else "Enviar Pedido no WhatsApp"}
        </button>
      </div>
    </div>
  </div>

  <script type="application/json" id="studioMenuConfig">{config_json}</script>
</section>
"""

    menu_css = """
/* === Cardápio Digital & Catálogo Pro === */
.menu-pro-section { padding-bottom: 110px; }
.store-meta-strip {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
  margin-top: 14px;
}
.meta-chip {
  font-size: 12px;
  padding: 5px 11px;
  border-radius: 999px;
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--muted);
}
.menu-controls {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 20px;
}
.menu-search-box {
  display: flex;
  align-items: center;
  gap: 10px;
  background: var(--surface);
  border: 1px solid var(--border-strong);
  border-radius: 14px;
  padding: 10px 14px;
}
.menu-search-box input {
  width: 100%;
  background: transparent;
  border: none;
  outline: none;
  color: var(--text);
  font-size: 14.5px;
}
.quick-filter-pills {
  display: flex;
  gap: 8px;
  overflow-x: auto;
  padding-bottom: 4px;
  scrollbar-width: none;
}
.quick-filter-pills::-webkit-scrollbar,
.cat-pills-scroll::-webkit-scrollbar,
.subcat-pills-scroll::-webkit-scrollbar,
.featured-carousel::-webkit-scrollbar { display: none; }

.qf-btn, .cat-pill, .subcat-pill {
  flex: 0 0 auto;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--muted);
  font-size: 12.5px;
  font-weight: 600;
  padding: 8px 14px;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}
.qf-btn.active, .cat-pill.active {
  background: var(--primary);
  color: var(--on-primary);
  border-color: var(--primary);
  box-shadow: 0 6px 18px rgba(var(--primary-rgb), 0.3);
}
.subcat-pill {
  font-size: 11.5px;
  padding: 6px 12px;
}
.subcat-pill.active {
  border-color: var(--primary);
  color: var(--primary);
  background: rgba(var(--primary-rgb), 0.14);
}

/* Featured Carousel */
.featured-wrap { margin-bottom: 22px; }
.featured-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.featured-head h3 { font-size: 16px; }
.muted-hint { font-size: 12px; color: var(--muted); }
.featured-carousel {
  display: flex;
  gap: 12px;
  overflow-x: auto;
  scroll-snap-type: x mandatory;
  padding-bottom: 6px;
}
.feat-card {
  flex: 0 0 min(245px, 76vw);
  scroll-snap-align: start;
  background: linear-gradient(155deg, rgba(var(--primary-rgb), 0.14), var(--surface) 60%);
  border: 1px solid rgba(var(--primary-rgb), 0.34);
  border-radius: var(--radius);
  padding: 15px;
  display: flex;
  flex-direction: column;
  gap: 7px;
  cursor: pointer;
}
.feat-top { display: flex; justify-content: space-between; align-items: center; }
.feat-emoji { font-size: 28px; }
.feat-card h4 { font-size: 15.5px; }
.feat-card p { font-size: 12.5px; color: var(--muted); display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.feat-bottom { margin-top: auto; display: flex; justify-content: space-between; align-items: center; padding-top: 6px; }

/* Sticky Categories & Submenus */
.cat-sticky-bar {
  position: sticky;
  top: 64px;
  z-index: 20;
  background: color-mix(in srgb, var(--bg) 88%, transparent);
  backdrop-filter: blur(14px);
  padding: 10px 0;
  margin-bottom: 18px;
  border-bottom: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.cat-pills-scroll, .subcat-pills-scroll {
  display: flex;
  gap: 8px;
  overflow-x: auto;
}

/* Groups */
.menu-group { margin-bottom: 30px; }
.menu-group-title {
  font-size: clamp(18px, 3vw, 24px);
  margin-bottom: 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--border);
  padding-bottom: 8px;
}
.menu-group-count { font-size: 12px; color: var(--muted); font-weight: 500; }

/* Layout 1: lista_ifood */
.menu-list-ifood {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
}
@media (min-width: 820px) {
  .menu-list-ifood { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
.m-card-ifood {
  display: flex;
  align-items: stretch;
  justify-content: space-between;
  gap: 14px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 14px;
  cursor: pointer;
  transition: border-color 0.2s ease, transform 0.2s ease;
}
.m-card-ifood:hover { border-color: rgba(var(--primary-rgb), 0.55); transform: translateY(-2px); }
.m-card-info { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 5px; }
.m-card-info h4 { font-size: 15.5px; font-weight: 700; }
.m-card-info p { font-size: 13px; color: var(--muted); display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.m-card-tags { display: flex; flex-wrap: wrap; gap: 5px; }
.m-price-row { display: flex; align-items: baseline; gap: 8px; margin-top: auto; padding-top: 4px; }
.m-price { font-size: 15.5px; font-weight: 800; color: var(--primary); }
.m-old-price { font-size: 12px; color: var(--muted); text-decoration: line-through; }
.m-thumb {
  width: 82px;
  min-height: 82px;
  border-radius: 14px;
  background: linear-gradient(145deg, rgba(var(--primary-rgb), 0.16), var(--surface-2));
  border: 1px solid var(--border);
  display: grid;
  place-items: center;
  font-size: 32px;
  flex-shrink: 0;
  position: relative;
  overflow: hidden;
}
.m-thumb img { width: 100%; height: 100%; object-fit: cover; }
.m-quick-plus {
  position: absolute;
  bottom: 5px;
  right: 5px;
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: var(--primary);
  color: var(--on-primary);
  border: none;
  font-weight: 800;
  font-size: 16px;
  display: grid;
  place-items: center;
  box-shadow: 0 4px 12px rgba(0,0,0,0.35);
}

/* Layout 2: grade_visual / carrossel_destaques */
.menu-grid-visual {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(240px, 100%), 1fr));
  gap: 14px;
}
.m-card-visual {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  cursor: pointer;
  transition: transform 0.22s ease, border-color 0.22s ease;
}
.m-card-visual:hover { transform: translateY(-3px); border-color: var(--primary); }
.m-visual-banner {
  height: 120px;
  background: linear-gradient(135deg, rgba(var(--primary-rgb), 0.22), rgba(var(--secondary-rgb), 0.14));
  display: grid;
  place-items: center;
  font-size: 46px;
  position: relative;
}
.m-visual-banner img { width: 100%; height: 100%; object-fit: cover; }
.m-visual-body { padding: 14px; display: flex; flex-direction: column; gap: 6px; flex: 1; }
.m-visual-body h4 { font-size: 16px; }
.m-visual-body p { font-size: 13px; color: var(--muted); flex: 1; }
.m-visual-foot { display: flex; justify-content: space-between; align-items: center; padding-top: 8px; }

/* Layout 4: editorial_fino */
.menu-editorial-list {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.m-row-editorial {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 14px;
  padding: 16px 10px;
  border-bottom: 1px dashed var(--border-strong);
  cursor: pointer;
  border-radius: 10px;
  transition: background 0.2s ease;
}
.m-row-editorial:hover { background: rgba(var(--primary-rgb), 0.06); }

/* Floating Cart Bar */
.floating-cart-bar {
  position: fixed;
  left: 14px;
  right: 14px;
  bottom: max(14px, env(safe-area-inset-bottom));
  max-width: 680px;
  margin: 0 auto;
  z-index: 60;
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  color: var(--on-primary);
  border: none;
  border-radius: 16px;
  padding: 14px 18px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 14px 36px rgba(0, 0, 0, 0.45);
  cursor: pointer;
  font-weight: 800;
  font-size: 15px;
}
.floating-cart-bar[hidden] { display: none; }
.fcb-left { display: flex; align-items: center; gap: 10px; }
.fcb-badge {
  background: rgba(0, 0, 0, 0.22);
  min-width: 28px;
  height: 28px;
  padding: 0 8px;
  border-radius: 999px;
  display: grid;
  place-items: center;
  font-size: 13px;
}

/* Modals & Cart Sheet */
.studio-modal-backdrop {
  position: fixed;
  inset: 0;
  z-index: 100;
  background: rgba(3, 6, 14, 0.72);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: flex-end;
  justify-content: center;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.24s ease;
}
@media (min-width: 640px) {
  .studio-modal-backdrop { align-items: center; padding: 20px; }
}
.studio-modal-backdrop.open { opacity: 1; pointer-events: auto; }
.studio-modal {
  width: 100%;
  max-width: 520px;
  max-height: 90dvh;
  background: var(--bg);
  border: 1px solid var(--border-strong);
  border-radius: 22px 22px 0 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
  transform: translateY(24px);
  transition: transform 0.26s cubic-bezier(0.22, 1, 0.36, 1);
}
@media (min-width: 640px) {
  .studio-modal { border-radius: 22px; }
}
.studio-modal-backdrop.open .studio-modal { transform: translateY(0); }

.modal-close-x {
  position: absolute;
  top: 12px;
  right: 12px;
  z-index: 5;
  width: 34px;
  height: 34px;
  border-radius: 50%;
  border: 1px solid var(--border-strong);
  background: rgba(0,0,0,0.45);
  color: #fff;
  cursor: pointer;
}
.modal-hero-visual {
  height: 120px;
  background: linear-gradient(135deg, rgba(var(--primary-rgb), 0.28), rgba(var(--secondary-rgb), 0.16));
  display: grid;
  place-items: center;
  font-size: 52px;
  flex-shrink: 0;
}
.modal-hero-visual img { width: 100%; height: 100%; object-fit: cover; }
.modal-scroll-body { padding: 16px; overflow-y: auto; display: flex; flex-direction: column; gap: 14px; }
.modal-title-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }
.modal-base-price { color: var(--primary); font-weight: 800; font-size: 18px; white-space: nowrap; }
.modal-desc { font-size: 13.5px; color: var(--muted); }
.modal-opt-group { display: flex; flex-direction: column; gap: 8px; }
.opt-group-head { display: flex; justify-content: space-between; align-items: center; }
.opt-list { display: flex; flex-direction: column; gap: 7px; }
.opt-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  border-radius: 12px;
  background: var(--surface);
  border: 1px solid var(--border);
  cursor: pointer;
  font-size: 13.5px;
}
.opt-row input { accent-color: var(--primary); margin-right: 8px; }
.opt-label { font-size: 13px; font-weight: 600; color: var(--muted); }
.modal-opt-group textarea, .checkout-fields input, .checkout-fields select {
  width: 100%;
  background: var(--surface);
  border: 1px solid var(--border-strong);
  border-radius: 12px;
  padding: 10px 12px;
  color: var(--text);
  font-size: 14px;
  outline: none;
}
.modal-footer-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px calc(12px + env(safe-area-inset-bottom));
  border-top: 1px solid var(--border);
  background: var(--surface);
}
.modal-footer-bar.single { display: block; }
.full-w { width: 100%; }
.qty-stepper {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 4px 10px;
  background: var(--bg);
}
.qty-stepper button {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  border: none;
  background: rgba(var(--primary-rgb), 0.16);
  color: var(--primary);
  font-size: 16px;
  font-weight: 800;
  cursor: pointer;
}
.modal-add-cta { flex: 1; }

/* Cart Drawer Specifics */
.cart-sheet-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 16px;
  border-bottom: 1px solid var(--border);
}
.modal-close-inline {
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--text);
  border-radius: 10px;
  padding: 6px 12px;
  font-size: 12.5px;
  cursor: pointer;
}
.cart-items-list { display: flex; flex-direction: column; gap: 10px; }
.cart-line {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 12px;
  display: flex;
  justify-content: space-between;
  gap: 10px;
  align-items: center;
}
.cart-line-meta { font-size: 12px; color: var(--muted); }
.checkout-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.checkout-seg {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
  background: var(--bg);
  padding: 4px;
  border-radius: 12px;
}
.seg-btn {
  border: none;
  background: transparent;
  color: var(--muted);
  padding: 9px;
  border-radius: 9px;
  font-weight: 700;
  font-size: 13px;
  cursor: pointer;
}
.seg-btn.active { background: var(--primary); color: var(--on-primary); }
.checkout-fields { display: flex; flex-direction: column; gap: 8px; }
.cart-summary-lines { display: flex; flex-direction: column; gap: 6px; border-top: 1px solid var(--border); padding-top: 10px; }
.sum-row { display: flex; justify-content: space-between; font-size: 13.5px; color: var(--muted); }
.sum-row.discount-row strong { color: #34d399; }
.sum-row.total { font-size: 16.5px; color: var(--text); padding-top: 4px; }
.sum-row.total strong { color: var(--primary); }
.empty-menu-msg { text-align: center; padding: 36px 16px; color: var(--muted); }
.modal-select {
  width: 100%; background: var(--surface); border: 1px solid var(--border-strong);
  border-radius: 12px; padding: 10px 12px; color: var(--text); font-size: 14px; outline: none;
}
.coupon-bar { display: flex; gap: 8px; }
.coupon-bar input {
  flex: 1; background: var(--bg); border: 1px solid var(--border-strong);
  border-radius: 11px; padding: 9px 11px; color: var(--text); font-size: 13px; text-transform: uppercase; outline: none;
}
.btn-coupon {
  padding: 9px 14px; border-radius: 11px; border: 1px solid var(--primary);
  background: rgba(var(--primary-rgb), 0.14); color: var(--primary); font-weight: 700; font-size: 12.5px; cursor: pointer;
}
.coupon-fb { font-size: 12px; color: #34d399; margin-top: -4px; }
.coupon-fb.err { color: #f87171; }
"""

    menu_js = """
(function initMenuPro() {
  const cfgEl = document.getElementById("studioMenuConfig");
  if (!cfgEl) return;
  const CFG = JSON.parse(cfgEl.textContent || "{}");
  const items = CFG.items || [];
  let activeCat = "ALL";
  let activeSubcat = "ALL";
  let activeQuick = "all";
  let searchQuery = "";
  let cart = [];
  let deliveryMode = "delivery";
  let currentItem = null;
  let modalQty = 1;
  let appliedCoupon = null;

  const fmt = (v) => "R$ " + Number(v || 0).toFixed(2).replace(".", ",");
  const esc = (s) => String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");

  const mount = document.getElementById("menuItemsMount");
  const catPills = document.getElementById("menuCatPills");
  const subcatPills = document.getElementById("menuSubcatPills");
  const featWrap = document.getElementById("menuFeaturedWrap");
  const featCarousel = document.getElementById("menuFeaturedCarousel");
  const searchInput = document.getElementById("menuSearchInput");
  const floatBtn = document.getElementById("floatingCartBtn");

  // Modal elements
  const modalBg = document.getElementById("itemModalBackdrop");
  const modalVisual = document.getElementById("modalItemVisual");
  const modalName = document.getElementById("modalItemName");
  const modalPrice = document.getElementById("modalItemPrice");
  const modalDesc = document.getElementById("modalItemDesc");
  const modalHalfBox = document.getElementById("modalHalfBox");
  const modalHalfToggle = document.getElementById("modalHalfToggle");
  const modalHalfSelect = document.getElementById("modalHalfSelect");
  const modalVarBox = document.getElementById("modalVariantsBox");
  const modalVarList = document.getElementById("modalVariantsList");
  const modalAddBox = document.getElementById("modalAddonsBox");
  const modalAddList = document.getElementById("modalAddonsList");
  const modalNote = document.getElementById("modalItemNote");
  const modalQtyVal = document.getElementById("modalQtyVal");
  const modalLiveTotal = document.getElementById("modalLiveTotal");

  // Cart drawer elements
  const cartBg = document.getElementById("cartDrawerBackdrop");
  const cartList = document.getElementById("cartItemsList");
  const chkPayment = document.getElementById("chkPayment");
  const chkChange = document.getElementById("chkChange");
  const chkAddressWrap = document.getElementById("chkAddressWrap");
  const chkCouponInput = document.getElementById("chkCouponInput");
  const btnApplyCoupon = document.getElementById("btnApplyCoupon");
  const chkCouponFb = document.getElementById("chkCouponFeedback");
  const chkDiscountRow = document.getElementById("chkDiscountRow");
  const chkDiscount = document.getElementById("chkDiscount");

  function renderFeatured() {
    const featured = items.filter((i) => i.featured).slice(0, 8);
    if (!featured.length) { featWrap.hidden = true; return; }
    featWrap.hidden = false;
    featCarousel.innerHTML = featured.map((i) => `
      <div class="feat-card" data-open-id="${i.id}">
        <div class="feat-top">
          <span class="feat-emoji">${i.image ? `<img src="${esc(i.image)}" style="width:42px;height:42px;border-radius:10px;object-fit:cover" />` : esc(i.emoji)}</span>
          ${i.tags[0] ? `<span class="tag-pill hot">${esc(i.tags[0])}</span>` : ""}
        </div>
        <h4>${esc(i.name)}</h4>
        <p>${esc(i.desc)}</p>
        <div class="feat-bottom">
          <strong class="m-price">${fmt(i.price)}</strong>
          <span class="tag-pill">+ Pedir</span>
        </div>
      </div>
    `).join("");
  }

  function renderCategories() {
    const cats = ["ALL", ...(CFG.categories || [])];
    catPills.innerHTML = cats.map((c) => `
      <button type="button" class="cat-pill ${activeCat === c ? "active" : ""}" data-cat="${esc(c)}">
        ${c === "ALL" ? "Todas" : esc(c)}
      </button>
    `).join("");

    const subs = activeCat !== "ALL" ? (CFG.subcatsByCat[activeCat] || []) : [];
    if (subs.length > 0) {
      subcatPills.hidden = false;
      subcatPills.innerHTML = ["ALL", ...subs].map((s) => `
        <button type="button" class="subcat-pill ${activeSubcat === s ? "active" : ""}" data-subcat="${esc(s)}">
          ${s === "ALL" ? "Todos em " + esc(activeCat) : esc(s)}
        </button>
      `).join("");
    } else {
      subcatPills.hidden = true;
    }
  }

  function filterItems() {
    return items.filter((i) => {
      if (activeCat !== "ALL" && i.category !== activeCat) return false;
      if (activeSubcat !== "ALL" && i.subcategory !== activeSubcat) return false;
      if (activeQuick === "featured" && !i.featured) return false;
      if (activeQuick === "promo" && !(i.old_price > i.price || i.tags.some((t) => /promo|oferta|combo/i.test(t)))) return false;
      if (activeQuick === "vegano" && !(/veg|fit|salada|natural/i.test(i.name + " " + i.desc + " " + i.tags.join(" ")))) return false;
      if (searchQuery) {
        const hay = (i.name + " " + i.desc + " " + i.category + " " + i.subcategory).toLowerCase();
        if (!hay.includes(searchQuery)) return false;
      }
      return true;
    });
  }

  function renderItemCard(i) {
    const tagsHtml = i.tags.slice(0, 2).map((t) => `<span class="tag-pill ${/promo|mais/i.test(t) ? "hot" : ""}">${esc(t)}</span>`).join("");
    const oldHtml = i.old_price > i.price ? `<span class="m-old-price">${fmt(i.old_price)}</span>` : "";
    const visual = i.image ? `<img src="${esc(i.image)}" alt="${esc(i.name)}" loading="lazy" />` : esc(i.emoji);

    if (CFG.layout === "grade_visual" || CFG.layout === "carrossel_destaques") {
      return `
        <article class="m-card-visual" data-open-id="${i.id}">
          <div class="m-visual-banner">${visual}</div>
          <div class="m-visual-body">
            ${tagsHtml ? `<div class="m-card-tags">${tagsHtml}</div>` : ""}
            <h4>${esc(i.name)}</h4>
            <p>${esc(i.desc)}</p>
            <div class="m-visual-foot">
              <div class="m-price-row"><span class="m-price">${fmt(i.price)}</span>${oldHtml}</div>
              <span class="tag-pill">+ Adicionar</span>
            </div>
          </div>
        </article>`;
    }
    if (CFG.layout === "editorial_fino") {
      return `
        <article class="m-row-editorial" data-open-id="${i.id}">
          <div class="m-card-info">
            <div class="m-card-tags">${tagsHtml}</div>
            <h4>${esc(i.name)}</h4>
            <p>${esc(i.desc)}</p>
          </div>
          <div class="m-price-row">
            ${oldHtml}
            <span class="m-price">${fmt(i.price)}</span>
          </div>
        </article>`;
    }
    return `
      <article class="m-card-ifood" data-open-id="${i.id}">
        <div class="m-card-info">
          ${tagsHtml ? `<div class="m-card-tags">${tagsHtml}</div>` : ""}
          <h4>${esc(i.name)}</h4>
          <p>${esc(i.desc)}</p>
          <div class="m-price-row">
            <span class="m-price">${fmt(i.price)}</span>
            ${oldHtml}
          </div>
        </div>
        <div class="m-thumb">
          ${visual}
          <span class="m-quick-plus">+</span>
        </div>
      </article>`;
  }

  function renderItems() {
    const filtered = filterItems();
    if (!filtered.length) {
      mount.innerHTML = `<div class="empty-menu-msg">Nenhum item encontrado com esse filtro.</div>`;
      return;
    }

    const grouped = {};
    filtered.forEach((i) => {
      const key = i.subcategory ? `${i.category} • ${i.subcategory}` : i.category;
      if (!grouped[key]) grouped[key] = [];
      grouped[key].push(i);
    });

    const wrapClass =
      CFG.layout === "editorial_fino"
        ? "menu-editorial-list"
        : CFG.layout === "grade_visual" || CFG.layout === "carrossel_destaques"
        ? "menu-grid-visual"
        : "menu-list-ifood";

    mount.innerHTML = Object.entries(grouped).map(([groupTitle, list]) => `
      <div class="menu-group">
        <h3 class="menu-group-title">
          <span>${esc(groupTitle)}</span>
          <span class="menu-group-count">${list.length} ${list.length === 1 ? "item" : "itens"}</span>
        </h3>
        <div class="${wrapClass}">
          ${list.map(renderItemCard).join("")}
        </div>
      </div>
    `).join("");
  }

  function calcModalUnitPrice() {
    if (!currentItem) return 0;
    let base = currentItem.price;
    const varChecked = modalVarList.querySelector("input:checked");
    if (varChecked) base = parseFloat(varChecked.dataset.price || base);

    if (modalHalfToggle && modalHalfToggle.checked && modalHalfSelect.value) {
      const other = items.find((x) => x.id === modalHalfSelect.value);
      if (other) {
        let p2 = other.price;
        if (varChecked && Array.isArray(other.variants) && other.variants.length) {
          const matchVar = other.variants.find((v) => String(v.name).toLowerCase() === String(varChecked.value).toLowerCase());
          if (matchVar) p2 = Number(matchVar.price) || p2;
        }
        base = CFG.halfRule === "avg" ? (base + p2) / 2 : Math.max(base, p2);
      }
    }

    let extras = 0;
    modalAddList.querySelectorAll("input:checked").forEach((cb) => {
      extras += parseFloat(cb.dataset.price || "0");
    });
    return base + extras;
  }

  function updateModalTotal() {
    modalQtyVal.textContent = String(modalQty);
    modalLiveTotal.textContent = fmt(calcModalUnitPrice() * modalQty);
  }

  function openItemModal(itemId) {
    currentItem = items.find((x) => x.id === itemId);
    if (!currentItem) return;
    modalQty = 1;
    modalNote.value = "";
    modalVisual.innerHTML = currentItem.image
      ? `<img src="${esc(currentItem.image)}" alt="${esc(currentItem.name)}" />`
      : esc(currentItem.emoji);
    modalName.textContent = currentItem.name;
    modalPrice.textContent = fmt(currentItem.price);
    modalDesc.textContent = currentItem.desc;

    // Pizza Meio-a-Meio
    const peers = currentItem.allow_half
      ? items.filter((x) => x.id !== currentItem.id && x.category === currentItem.category && x.allow_half)
      : [];
    if (peers.length > 0 && modalHalfBox) {
      modalHalfBox.hidden = false;
      modalHalfToggle.checked = false;
      modalHalfSelect.hidden = true;
      modalHalfSelect.innerHTML = peers
        .map((p) => `<option value="${p.id}">½ ${esc(p.name)} (${fmt(p.price)})</option>`)
        .join("");
    } else if (modalHalfBox) {
      modalHalfBox.hidden = true;
      modalHalfToggle.checked = false;
    }

    if (currentItem.variants && currentItem.variants.length) {
      modalVarBox.hidden = false;
      modalVarList.innerHTML = currentItem.variants.map((v, idx) => `
        <label class="opt-row">
          <span><input type="radio" name="itemVariant" value="${esc(v.name)}" data-price="${v.price}" ${idx === 0 ? "checked" : ""} />${esc(v.name)}</span>
          <strong>${fmt(v.price)}</strong>
        </label>
      `).join("");
    } else {
      modalVarBox.hidden = true;
      modalVarList.innerHTML = "";
    }

    if (currentItem.addons && currentItem.addons.length) {
      modalAddBox.hidden = false;
      modalAddList.innerHTML = currentItem.addons.map((a) => `
        <label class="opt-row">
          <span><input type="checkbox" value="${esc(a.name)}" data-price="${a.price}" />${esc(a.name)}</span>
          <strong>+ ${fmt(a.price)}</strong>
        </label>
      `).join("");
    } else {
      modalAddBox.hidden = true;
      modalAddList.innerHTML = "";
    }

    updateModalTotal();
    modalBg.classList.add("open");
    modalBg.setAttribute("aria-hidden", "false");
  }

  function closeItemModal() {
    modalBg.classList.remove("open");
    modalBg.setAttribute("aria-hidden", "true");
  }

  function calcTotals() {
    const subtotal = cart.reduce((acc, c) => acc + c.unitPrice * c.qty, 0);
    let fee = deliveryMode === "delivery" ? Number(CFG.deliveryFee || 0) : 0;
    let discount = 0;
    if (appliedCoupon && subtotal > 0) {
      if (appliedCoupon.type === "percent") {
        discount = subtotal * (Number(appliedCoupon.value || 0) / 100);
      } else if (appliedCoupon.type === "fixed") {
        discount = Math.min(subtotal, Number(appliedCoupon.value || 0));
      } else if (appliedCoupon.type === "free_shipping") {
        fee = 0;
      }
    }
    const total = Math.max(0, subtotal - discount) + (cart.length > 0 ? fee : 0);
    return { subtotal, discount, fee, total };
  }

  function updateCartUI() {
    const count = cart.reduce((acc, c) => acc + c.qty, 0);
    const { subtotal, discount, fee, total } = calcTotals();

    floatBtn.hidden = count === 0;
    document.getElementById("fcbCount").textContent = String(count);
    document.getElementById("fcbTotal").textContent = fmt(total);

    document.getElementById("chkSubtotal").textContent = fmt(subtotal);
    if (discount > 0) {
      chkDiscountRow.hidden = false;
      chkDiscount.textContent = "- " + fmt(discount);
    } else {
      chkDiscountRow.hidden = true;
    }
    document.getElementById("chkFee").textContent = fee > 0 ? fmt(fee) : "Grátis";
    document.getElementById("chkFeeRow").style.display = deliveryMode === "delivery" ? "flex" : "none";
    document.getElementById("chkTotal").textContent = fmt(total);

    if (!cart.length) {
      cartList.innerHTML = `<p class="empty-menu-msg">Seu carrinho está vazio.</p>`;
      return;
    }

    cartList.innerHTML = cart.map((c, idx) => {
      const details = [c.variant, c.addons.join(", "), c.note ? "Obs: " + c.note : ""].filter(Boolean).join(" • ");
      return `
        <div class="cart-line">
          <div>
            <strong>${c.qty}x ${esc(c.name)}</strong>
            ${details ? `<div class="cart-line-meta">${esc(details)}</div>` : ""}
            <div class="m-price">${fmt(c.unitPrice * c.qty)}</div>
          </div>
          <div class="qty-stepper">
            <button type="button" data-cart-dec="${idx}">−</button>
            <span>${c.qty}</span>
            <button type="button" data-cart-inc="${idx}">+</button>
          </div>
        </div>`;
    }).join("");
  }

  // Event bindings
  document.addEventListener("click", (e) => {
    const openEl = e.target.closest("[data-open-id]");
    if (openEl) { openItemModal(openEl.dataset.openId); return; }

    const catEl = e.target.closest("[data-cat]");
    if (catEl) { activeCat = catEl.dataset.cat; activeSubcat = "ALL"; renderCategories(); renderItems(); return; }

    const subEl = e.target.closest("[data-subcat]");
    if (subEl) { activeSubcat = subEl.dataset.subcat; renderCategories(); renderItems(); return; }

    const qf = e.target.closest("[data-filter]");
    if (qf) {
      activeQuick = qf.dataset.filter;
      document.querySelectorAll(".qf-btn").forEach((b) => b.classList.toggle("active", b === qf));
      renderItems();
      return;
    }

    const dec = e.target.closest("[data-cart-dec]");
    if (dec) { const i = Number(dec.dataset.cartDec); cart[i].qty -= 1; if (cart[i].qty <= 0) cart.splice(i, 1); updateCartUI(); return; }

    const inc = e.target.closest("[data-cart-inc]");
    if (inc) { const i = Number(inc.dataset.cartInc); cart[i].qty += 1; updateCartUI(); return; }

    const seg = e.target.closest("[data-delivery]");
    if (seg) {
      deliveryMode = seg.dataset.delivery;
      document.querySelectorAll(".seg-btn").forEach((b) => b.classList.toggle("active", b === seg));
      chkAddressWrap.style.display = deliveryMode === "delivery" ? "block" : "none";
      updateCartUI();
    }
  });

  if (modalHalfToggle) {
    modalHalfToggle.addEventListener("change", () => {
      modalHalfSelect.hidden = !modalHalfToggle.checked;
      updateModalTotal();
    });
  }

  if (btnApplyCoupon) {
    btnApplyCoupon.addEventListener("click", () => {
      const code = (chkCouponInput.value || "").trim().toUpperCase();
      const found = (CFG.coupons || []).find((c) => String(c.code || "").toUpperCase() === code);
      chkCouponFb.hidden = false;
      if (found) {
        appliedCoupon = found;
        chkCouponFb.className = "coupon-fb";
        chkCouponFb.textContent = `✓ Cupom ${found.code} aplicado (${found.label || "desconto ativo"})!`;
        if (window.studioSound) window.studioSound("add");
      } else {
        appliedCoupon = null;
        chkCouponFb.className = "coupon-fb err";
        chkCouponFb.textContent = "Cupom inválido ou expirado.";
      }
      updateCartUI();
    });
  }

  searchInput.addEventListener("input", () => { searchQuery = searchInput.value.trim().toLowerCase(); renderItems(); });
  modalBg.addEventListener("change", updateModalTotal);
  modalBg.addEventListener("click", (e) => { if (e.target === modalBg) closeItemModal(); });
  document.getElementById("modalCloseBtn").addEventListener("click", closeItemModal);
  document.getElementById("modalQtyMinus").addEventListener("click", () => { if (modalQty > 1) { modalQty--; updateModalTotal(); } });
  document.getElementById("modalQtyPlus").addEventListener("click", () => { modalQty++; updateModalTotal(); });

  document.getElementById("modalAddConfirm").addEventListener("click", () => {
    if (!currentItem) return;
    const varChecked = modalVarList.querySelector("input:checked");
    const variant = varChecked ? varChecked.value : "";
    const addons = Array.from(modalAddList.querySelectorAll("input:checked")).map((c) => c.value);
    const note = modalNote.value.trim();
    const unitPrice = calcModalUnitPrice();

    let itemTitle = currentItem.name;
    if (modalHalfToggle && modalHalfToggle.checked && modalHalfSelect.value) {
      const other = items.find((x) => x.id === modalHalfSelect.value);
      if (other) itemTitle = `½ ${currentItem.name} + ½ ${other.name}`;
    }

    const addonsKey = [...addons].sort().join("|");
    const existing = cart.find(
      (c) =>
        c.id === currentItem.id &&
        c.name === itemTitle &&
        c.variant === variant &&
        [...c.addons].sort().join("|") === addonsKey &&
        c.note === note
    );
    if (existing) {
      existing.qty += modalQty;
    } else {
      cart.push({ id: currentItem.id, name: itemTitle, variant, addons, note, qty: modalQty, unitPrice });
    }
    updateCartUI();
    closeItemModal();
    if (window.studioSound) window.studioSound("add");
    if (window.studioToast) window.studioToast(`✓ ${itemTitle} adicionado!`);
  });

  floatBtn.addEventListener("click", () => {
    updateCartUI();
    cartBg.classList.add("open");
    cartBg.setAttribute("aria-hidden", "false");
  });

  const closeCart = () => { cartBg.classList.remove("open"); cartBg.setAttribute("aria-hidden", "true"); };
  document.getElementById("cartCloseBtn").addEventListener("click", closeCart);
  cartBg.addEventListener("click", (e) => { if (e.target === cartBg) closeCart(); });
  const chkNeighborhood = document.getElementById("chkNeighborhood");
  const chkPixBox = document.getElementById("chkPixBox");
  const chkPixQr = document.getElementById("chkPixQr");
  const chkPixPayload = document.getElementById("chkPixPayload");
  const btnCopyPixCode = document.getElementById("btnCopyPixCode");

  // 1. Horário Inteligente (Aberto / Fechado automático pelo relógio do aparelho)
  (function syncOpenHours() {
    const pill = document.getElementById("storeLiveStatusPill");
    if (!pill || !CFG.openHours) return;
    let startMin = null, endMin = null;
    if (typeof CFG.openHours === "string") {
      const m = CFG.openHours.match(/(\\d{1,2})(?::(\\d{2}))?\\s*[-aàás]+\\s*(\\d{1,2})(?::(\\d{2}))?/i);
      if (m) {
        startMin = Number(m[1]) * 60 + Number(m[2] || 0);
        endMin = Number(m[3]) * 60 + Number(m[4] || 0);
      }
    } else if (typeof CFG.openHours === "object") {
      startMin = Number(CFG.openHours.open || 9) * 60;
      endMin = Number(CFG.openHours.close || 22) * 60;
    }
    if (startMin === null || endMin === null) return;
    const now = new Date();
    const curMin = now.getHours() * 60 + now.getMinutes();
    const isOpen = endMin >= startMin ? (curMin >= startMin && curMin <= endMin) : (curMin >= startMin || curMin <= endMin);
    pill.className = isOpen ? "tag-pill green" : "tag-pill hot";
    pill.textContent = isOpen ? "● Aberto agora" : "● Fechado no momento";
  })();

  // 2. Cartão Fidelidade Digital (salvo no navegador do cliente)
  const loyaltyKey = "studio_loyalty_" + location.pathname;
  function renderLoyaltyCard() {
    const box = document.getElementById("menuLoyaltyCard");
    if (!box || !CFG.loyaltyGoal || CFG.loyaltyGoal <= 0) return;
    const count = Math.min(CFG.loyaltyGoal, parseInt(localStorage.getItem(loyaltyKey) || "0", 10) || 0);
    box.hidden = false;
    const dots = Array.from({ length: CFG.loyaltyGoal }, (_, i) =>
      `<span class="loy-stamp ${i < count ? "filled" : ""}">${i < count ? "★" : i + 1}</span>`
    ).join("");
    const msg = count >= CFG.loyaltyGoal
      ? "🎉 Parabéns! Você completou o cartão — avise no WhatsApp para resgatar seu prêmio!"
      : `Faltam ${CFG.loyaltyGoal - count} pedido(s) para ganhar 1 brinde especial!`;
    box.innerHTML = `<div class="loy-top"><strong>🎁 Cartão Fidelidade (${count}/${CFG.loyaltyGoal})</strong><small>${msg}</small></div><div class="loy-dots">${dots}</div>`;
  }
  renderLoyaltyCard();

  // 3. Taxa de Entrega por Bairro
  if (chkNeighborhood && Array.isArray(CFG.neighborhoodFees) && CFG.neighborhoodFees.length) {
    chkNeighborhood.hidden = false;
    chkNeighborhood.innerHTML =
      `<option value="">Selecione seu bairro (taxa padrão)</option>` +
      CFG.neighborhoodFees.map((b, idx) => `<option value="${idx}">${esc(b.name)} (+ ${fmt(Number(b.fee || 0))})</option>`).join("");
    chkNeighborhood.addEventListener("change", () => updateCartUI());
  }

  // 4. Gerador Pix Copia-e-Cola (EMV BR Code com CRC16-CCITT real)
  function buildPixPayload(key, name, amount) {
    const tlv = (id, val) => id + String(val.length).padStart(2, "0") + val;
    const cleanName = String(name || "LOJA").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^A-Za-z0-9 ]/g, "").slice(0, 25).toUpperCase() || "LOJA";
    const gui = tlv("00", "br.gov.bcb.pix") + tlv("01", String(key).trim());
    let payload = tlv("00", "01") + tlv("26", gui) + tlv("52", "0000") + tlv("53", "986");
    if (amount > 0) payload += tlv("54", Number(amount).toFixed(2));
    payload += tlv("58", "BR") + tlv("59", cleanName) + tlv("60", "BRASIL") + tlv("62", tlv("05", "PEDIDO")) + "6304";
    let crc = 0xFFFF;
    for (let i = 0; i < payload.length; i++) {
      crc ^= payload.charCodeAt(i) << 8;
      for (let j = 0; j < 8; j++) crc = (crc & 0x8000) ? ((crc << 1) ^ 0x1021) : (crc << 1);
    }
    return payload + (crc & 0xFFFF).toString(16).toUpperCase().padStart(4, "0");
  }

  function syncPixUI() {
    if (!chkPixBox) return;
    const { total } = calcTotals();
    if (chkPayment.value === "Pix" && CFG.pixKey && total > 0) {
      const code = buildPixPayload(CFG.pixKey, CFG.storeName, total);
      chkPixBox.hidden = false;
      chkPixPayload.textContent = code;
      chkPixQr.src = `https://api.qrserver.com/v1/create-qr-code/?size=220x220&margin=8&data=${encodeURIComponent(code)}`;
    } else {
      chkPixBox.hidden = true;
    }
  }

  if (btnCopyPixCode) {
    btnCopyPixCode.addEventListener("click", async () => {
      const code = chkPixPayload.textContent || "";
      if (!code) return;
      try { await navigator.clipboard.writeText(code); } catch (e) {}
      if (window.studioToast) window.studioToast("⚡ Código Pix copiado!");
    });
  }

  const origCalcTotals = calcTotals;
  calcTotals = function() {
    const base = origCalcTotals();
    if (deliveryMode === "delivery" && chkNeighborhood && !chkNeighborhood.hidden && chkNeighborhood.value !== "") {
      const nb = CFG.neighborhoodFees[Number(chkNeighborhood.value)];
      if (nb) {
        let fee = Number(nb.fee || 0);
        if (appliedCoupon && appliedCoupon.type === "free_shipping") fee = 0;
        const total = Math.max(0, base.subtotal - base.discount) + (cart.length > 0 ? fee : 0);
        return { subtotal: base.subtotal, discount: base.discount, fee, total };
      }
    }
    return base;
  };

  const origUpdateCartUI = updateCartUI;
  updateCartUI = function() {
    origUpdateCartUI();
    syncPixUI();
  };

  chkPayment.addEventListener("change", () => {
    chkChange.hidden = chkPayment.value !== "Dinheiro";
    syncPixUI();
  });

  document.getElementById("btnFinishWhatsapp").addEventListener("click", () => {
    if (!cart.length) return;
    const { subtotal, discount, fee, total } = calcTotals();
    if (CFG.minOrder > 0 && subtotal < CFG.minOrder) {
      if (window.studioToast) window.studioToast(`Pedido mínimo: ${fmt(CFG.minOrder)}`);
      return;
    }
    const customer = document.getElementById("chkName").value.trim();
    const address = document.getElementById("chkAddress").value.trim();
    const nbName = chkNeighborhood && !chkNeighborhood.hidden && chkNeighborhood.value !== "" && CFG.neighborhoodFees[Number(chkNeighborhood.value)]
      ? CFG.neighborhoodFees[Number(chkNeighborhood.value)].name : "";
    const payment = chkPayment.value;
    const change = chkChange.value.trim();

    if (CFG.loyaltyGoal > 0) {
      const prev = parseInt(localStorage.getItem(loyaltyKey) || "0", 10) || 0;
      localStorage.setItem(loyaltyKey, String(prev >= CFG.loyaltyGoal ? 1 : prev + 1));
      renderLoyaltyCard();
    }

    const lines = [
      `Olá *${CFG.storeName}*! Gostaria de fazer um pedido:`,
      "",
      ...cart.map((c) => {
        const extra = [c.variant, c.addons.length ? "Adicionais: " + c.addons.join(", ") : "", c.note ? "Obs: " + c.note : ""].filter(Boolean).join(" | ");
        return `• *${c.qty}x ${c.name}* (${fmt(c.unitPrice * c.qty)})${extra ? "\\n   _" + extra + "_" : ""}`;
      }),
      "",
      `Subtotal: ${fmt(subtotal)}`,
      appliedCoupon ? `Cupom (${appliedCoupon.code}): ${discount > 0 ? "- " + fmt(discount) : "Entrega Grátis"}` : "",
      deliveryMode === "delivery" ? `Entrega${nbName ? " (" + nbName + ")" : ""}: ${fee > 0 ? fmt(fee) : "Grátis"}` : "Retirada no local",
      `*Total: ${fmt(total)}*`,
      `Pagamento: ${payment}${payment === "Dinheiro" && change ? " (Troco p/ " + change + ")" : ""}`,
      customer ? `Cliente: ${customer}` : "",
      deliveryMode === "delivery" && address ? `Endereço: ${address}` : "",
    ].filter((l) => l !== "");

    const text = encodeURIComponent(lines.join("\\n"));
    const url = CFG.whatsapp ? `https://wa.me/${CFG.whatsapp}?text=${text}` : `https://wa.me/?text=${text}`;
    if (window.studioSound) window.studioSound("success");
    window.open(url, "_blank");
  });

  renderFeatured();
  renderCategories();
  renderItems();
})();
"""
    menu_css += """
.loyalty-strip { margin-bottom: 18px; display: flex; flex-direction: column; gap: 10px; }
.loy-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 6px; font-size: 13.5px; }
.loy-top small { color: var(--muted); font-size: 12px; }
.loy-dots { display: flex; flex-wrap: wrap; gap: 7px; }
.loy-stamp { width: 30px; height: 30px; border-radius: 50%; border: 1.5px dashed var(--border-strong); display: grid; place-items: center; font-size: 11.5px; font-weight: 800; color: var(--muted); }
.loy-stamp.filled { background: var(--primary); color: var(--on-primary); border-style: solid; border-color: var(--primary); }
.pix-checkout-box { margin-top: 8px; padding: 12px; border-radius: 14px; border: 1px solid rgba(16,185,129,0.4); background: rgba(16,185,129,0.08); display: flex; flex-direction: column; align-items: center; gap: 8px; }
.pix-head { width: 100%; display: flex; justify-content: space-between; align-items: center; font-size: 13px; }
.pix-qr-img { width: 150px; height: 150px; border-radius: 12px; background: #fff; padding: 6px; }
.pix-code-txt { width: 100%; font-size: 10.5px; word-break: break-all; background: var(--bg); padding: 7px; border-radius: 8px; max-height: 54px; overflow: hidden; color: var(--muted); }
"""
    return menu_html, menu_css, menu_js
