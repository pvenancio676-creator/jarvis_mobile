#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio Neural - Registry Unificado de Todos os Blocos (50+ componentes)
"""

from typing import Any, Dict, Tuple

from studio.blocks.footers import render_floating_whatsapp, render_footer
from studio.blocks.heroes import render_hero
from studio.blocks.menu_commerce import render_menu_pro
from studio.blocks.navigation import render_navigation
from studio.blocks.sections_commerce_pro import render_commerce_pro_block
from studio.blocks.sections_content import render_content_block
from studio.blocks.sections_conversion import render_conversion_block
from studio.blocks.sections_dashboard import render_dashboard_block
from studio.blocks.sections_marketing import render_marketing_block
from studio.blocks.sections_social import render_social_block
from studio.blocks.sections_special import render_special_block
from studio.blocks.sections_systems import render_system_block

HERO_BLOCKS = {
    "hero_impact",
    "hero_split",
    "hero_store_cover",
    "hero_bento",
    "hero_editorial",
    "hero_lead_capture",
    "hero_app_mockup",
    "hero_fullscreen",
    "hero_biolink",
}

MARKETING_BLOCKS = {
    "bento_grid",
    "services_grid",
    "feature_tabs",
    "pricing_table",
    "comparison",
    "how_it_works",
    "trust_badges",
    "cta_banner",
    "booking_whatsapp",
    "biolink_links",
}

SOCIAL_BLOCKS = {
    "logo_marquee",
    "testimonials",
    "google_reviews",
    "gallery_portfolio",
    "team_grid",
    "about_story",
    "faq_accordion",
    "location_hours",
}

DASHBOARD_BLOCKS = {
    "kpi_cards",
    "charts_section",
    "data_table",
    "activity_feed",
}

SPECIAL_BLOCKS = {
    "before_after",
    "event_invite",
    "countdown_offer",
    "proposal_block",
}

COMMERCE_PRO_BLOCKS = {
    "build_your_own",
    "catalog_filter_compare",
}

CONVERSION_BLOCKS = {
    "interactive_quiz",
    "live_calculator",
    "discount_wheel",
    "social_proof_toast",
}

CONTENT_BLOCKS = {
    "gallery_lightbox_video",
    "blog_articles",
    "timeline_story",
    "booking_pro",
    "event_gifts_pix",
    "biolink_media",
}

SYSTEM_BLOCKS = {
    "receipt_builder",
    "job_triage_form",
}

ALL_BLOCKS = sorted(
    HERO_BLOCKS
    | MARKETING_BLOCKS
    | SOCIAL_BLOCKS
    | DASHBOARD_BLOCKS
    | SPECIAL_BLOCKS
    | COMMERCE_PRO_BLOCKS
    | CONVERSION_BLOCKS
    | CONTENT_BLOCKS
    | SYSTEM_BLOCKS
    | {"menu_pro"}
)


def render_block(
    block_id: str,
    data: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
    section_index: int = 0,
) -> Tuple[str, str, str, str, str]:
    """Despacha um block_id para o renderizador correspondente e retorna (html, css, js, css_key, js_key)."""
    bid = str(block_id or "").strip().lower()

    if bid == "menu_pro":
        h, c, j = render_menu_pro(data, blueprint, theme, section_index)
        return h, c, j, "menu_pro", "menu_pro"

    if bid in HERO_BLOCKS:
        h, c, j = render_hero(bid, data, blueprint, theme)
        return h, c, j, "heroes", f"hero_{bid}_{section_index}"

    if bid in MARKETING_BLOCKS:
        h, c, j = render_marketing_block(bid, data, blueprint, theme, section_index)
        return h, c, j, "marketing", f"mkt_{bid}_{section_index}"

    if bid in SOCIAL_BLOCKS:
        h, c, j = render_social_block(bid, data, blueprint, theme, section_index)
        return h, c, j, "social", f"soc_{bid}_{section_index}"

    if bid in DASHBOARD_BLOCKS:
        h, c, j = render_dashboard_block(bid, data, blueprint, theme, section_index)
        return h, c, j, "dashboard", f"dash_{bid}_{section_index}"

    if bid in SPECIAL_BLOCKS:
        h, c, j = render_special_block(bid, data, blueprint, theme, section_index)
        return h, c, j, "special", f"spc_{bid}_{section_index}"

    if bid in COMMERCE_PRO_BLOCKS:
        h, c, j = render_commerce_pro_block(bid, data, blueprint, theme, section_index)
        return h, c, j, "commerce_pro", f"cpro_{bid}_{section_index}"

    if bid in CONVERSION_BLOCKS:
        h, c, j = render_conversion_block(bid, data, blueprint, theme, section_index)
        return h, c, j, "conversion", f"conv_{bid}_{section_index}"

    if bid in CONTENT_BLOCKS:
        h, c, j = render_content_block(bid, data, blueprint, theme, section_index)
        return h, c, j, "content", f"cnt_{bid}_{section_index}"

    if bid in SYSTEM_BLOCKS:
        h, c, j = render_system_block(bid, data, blueprint, theme, section_index)
        return h, c, j, "systems", f"sys_{bid}_{section_index}"

    return "", "", "", "", ""


__all__ = [
    "ALL_BLOCKS",
    "HERO_BLOCKS",
    "MARKETING_BLOCKS",
    "SOCIAL_BLOCKS",
    "DASHBOARD_BLOCKS",
    "SPECIAL_BLOCKS",
    "COMMERCE_PRO_BLOCKS",
    "CONVERSION_BLOCKS",
    "CONTENT_BLOCKS",
    "SYSTEM_BLOCKS",
    "render_block",
    "render_navigation",
    "render_footer",
    "render_floating_whatsapp",
]
