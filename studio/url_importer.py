#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - Leitor de Link (URL -> Super Studio)
Lê qualquer site público, cardápio antigo ou Linktree/Instabio em Python puro,
extrai nome da marca, descrição, WhatsApp, itens com preços e links sociais,
e devolve parâmetros prontos para recriar uma versão profissional no Super Studio!
"""

import html
import re
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from typing import Any, Dict, List


class _PageExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self._skip = False
        self._in_title = False
        self._in_h1 = False
        self._in_a = False
        self._cur_href = ""
        self._cur_a_text: List[str] = []

        self.title = ""
        self.meta_desc = ""
        self.h1 = ""
        self.lines: List[str] = []
        self.links: List[Dict[str, str]] = []

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        attr_map = dict(attrs)
        if t in ("script", "style", "noscript", "svg"):
            self._skip = True
            return
        if t == "title":
            self._in_title = True
        elif t == "h1":
            self._in_h1 = True
        elif t == "meta":
            name = str(attr_map.get("name") or attr_map.get("property") or "").lower()
            if name in ("description", "og:description") and not self.meta_desc:
                self.meta_desc = str(attr_map.get("content") or "").strip()
            if name == "og:title" and not self.title:
                self.title = str(attr_map.get("content") or "").strip()
        elif t == "a":
            href = str(attr_map.get("href") or "").strip()
            if href and not href.startswith(("#", "javascript:", "mailto:")):
                self._in_a = True
                self._cur_href = href
                self._cur_a_text = []

    def handle_endtag(self, tag):
        t = tag.lower()
        if t in ("script", "style", "noscript", "svg"):
            self._skip = False
        elif t == "title":
            self._in_title = False
        elif t == "h1":
            self._in_h1 = False
        elif t == "a" and self._in_a:
            lbl = re.sub(r"\s+", " ", "".join(self._cur_a_text)).strip()
            if lbl and self._cur_href:
                self.links.append({"label": lbl[:60], "href": self._cur_href})
            self._in_a = False
            self._cur_href = ""
            self._cur_a_text = []

    def handle_data(self, data):
        if self._skip:
            return
        txt = re.sub(r"\s+", " ", data or "").strip()
        if not txt:
            return
        if self._in_title and not self.title:
            self.title = txt[:90]
        if self._in_h1 and not self.h1:
            self.h1 = txt[:90]
        if self._in_a:
            self._cur_a_text.append(txt + " ")
        if len(txt) >= 2:
            self.lines.append(txt)


def import_from_url(url: str) -> Dict[str, Any]:
    """Lê uma URL pública e extrai estrutura completa para o Super Studio."""
    raw = (url or "").strip()
    if not raw:
        raise ValueError("Informe uma URL válida.")
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw

    parsed = urllib.parse.urlparse(raw)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("URL inválida.")
    host = parsed.hostname or ""
    if host in ("localhost", "127.0.0.1", "0.0.0.0") or host.startswith(("192.168.", "10.", "172.16.")):
        raise ValueError("Informe um link público da internet.")

    req = urllib.request.Request(
        raw,
        headers={
            "User-Agent": "Mozilla/5.0 (Linux; Android 14; Mobile) AppleWebKit/537.36 Chrome/126.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            raw_bytes = resp.read(450_000)
            charset = resp.headers.get_content_charset() or "utf-8"
            page_html = raw_bytes.decode(charset, errors="ignore")
    except Exception as exc:
        raise RuntimeError(f"Não consegui acessar o link ({exc}). Verifique se o site está online e público.")

    parser = _PageExtractor()
    parser.feed(page_html)

    full_text = "\n".join(parser.lines)
    brand = html.unescape(parser.h1 or parser.title or host.replace("www.", "").split(".")[0].title()).strip()
    brand = re.split(r"\s*[|•—–-]\s*", brand)[0].strip()[:48] or "Marca Importada"
    tagline = html.unescape(parser.meta_desc or "").strip()[:180]

    # Detecta WhatsApp em links wa.me / api.whatsapp.com ou telefones no texto
    whatsapp = ""
    for lk in parser.links:
        href = lk["href"]
        m = re.search(r"(?:wa\.me/|phone=)(\d{10,15})", href)
        if m:
            whatsapp = m.group(1)
            break
    if not whatsapp:
        pm = re.search(r"(?:\+?55\s*)?(?:\(?\d{2}\)?\s*)9\d{4}[-\s]?\d{4}", full_text)
        if pm:
            whatsapp = re.sub(r"\D+", "", pm.group(0))

    # Extrai itens com preço (R$ XX,XX)
    items: List[Dict[str, Any]] = []
    price_re = re.compile(r"R\$\s*(\d{1,4}(?:[.,]\d{2})?)")
    seen_names = set()
    for i, line in enumerate(parser.lines):
        m = price_re.search(line)
        if m:
            price = "R$ " + m.group(1).replace(".", ",")
            if "," not in price:
                price += ",00"
            before = line[: m.start()].strip(" .-–—|:")
            if len(before) < 3 and i > 0:
                before = parser.lines[i - 1][:60].strip(" .-–—|:")
            if 3 <= len(before) <= 75 and before.lower() not in seen_names:
                seen_names.add(before.lower())
                desc = parser.lines[i + 1][:120] if i + 1 < len(parser.lines) and not price_re.search(parser.lines[i + 1]) else ""
                items.append({"name": before, "price": price, "desc": desc, "category": "Destaques"})
            if len(items) >= 24:
                break

    # Detecta se é estilo Linktree / BioLink
    is_biolink = any(dom in host.lower() for dom in ("linktr.ee", "bio.link", "beacons.ai", "instabio", "taplink", "milkshake"))
    clean_links = []
    seen_hrefs = set()
    for lk in parser.links:
        href = urllib.parse.urljoin(raw, lk["href"])
        if href not in seen_hrefs and len(lk["label"]) >= 2:
            seen_hrefs.add(href)
            icon = "📲" if "wa.me" in href or "whats" in href.lower() else ("📸" if "instagram" in href.lower() else "🔗")
            clean_links.append({"icon": icon, "label": lk["label"], "sub": "Acessar link", "href": href, "highlight": len(clean_links) == 0})
        if len(clean_links) >= 8:
            break

    args: Dict[str, Any] = {
        "name": brand,
        "tagline": tagline or f"Versão moderna e profissional de {brand}.",
        "whatsapp": whatsapp,
    }
    if is_biolink or (not items and len(clean_links) >= 3 and len(parser.lines) < 35):
        args["architecture"] = "biolink_pro"
        args["links"] = clean_links
    elif items:
        args["architecture"] = "cardapio_delivery"
        args["items"] = items

    return {
        "ok": True,
        "source_url": raw,
        "args": args,
        "prompt_hint": f"{brand} {tagline} {' '.join(parser.lines[:25])}",
        "detected_items": len(items),
        "detected_links": len(clean_links),
    }
