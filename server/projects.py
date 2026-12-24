#!/usr/bin/env python3
"""
J.A.R.V.I.S. Mobile - Gerenciador de Projetos & Edição Cirúrgica (Fase 3 - Super Studio)
- Compila projetos usando o Super Studio (35+ blocos, 10 backgrounds, Multi-Skill)
- Edição Cirúrgica: altera preços/itens por NOME ou POSIÇÃO (ex: 1º item),
  adiciona/remove/troca blocos, muda background, fonte, layout de cardápio e link SEO
- Clona/adapta projetos existentes para novos clientes
- Exporta projeto pronto em .zip
"""

import base64
import copy
import json
import os
import re
import shutil
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from studio.compiler import build_project_zip_bytes, compile_blueprint_to_html, normalize_price
from studio.design_system import sanitize_color
from studio.skills.catalog import hydrate_blueprint

META_FILENAME = "jarvis_project.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def resolve_projects_dir() -> Path:
    env_dir = os.environ.get("JARVIS_PROJECTS_DIR")
    candidates = []
    if env_dir:
        candidates.append(Path(env_dir))
    candidates.append(Path("/sdcard/JarvisProjetos"))
    candidates.append(BASE_DIR / "projects")

    for path in candidates:
        try:
            path.mkdir(parents=True, exist_ok=True)
            test_file = path / ".jarvis_write_test"
            test_file.write_text("ok", encoding="utf-8")
            test_file.unlink(missing_ok=True)
            return path
        except OSError:
            continue

    fallback = BASE_DIR / "projects"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


def slugify(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", norm.lower()).strip("-")
    return slug[:48] or "meu-projeto"


def _find_menu_items_list(meta: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Retorna a lista ativa de itens (de menu_pro se existir, senão meta['items'])."""
    for sec in meta.get("sections") or []:
        if isinstance(sec, dict) and sec.get("block") == "menu_pro":
            data = sec.setdefault("data", {})
            if isinstance(data.get("items"), list):
                return data["items"]
            data["items"] = list(meta.get("items") or [])
            return data["items"]
    items = meta.setdefault("items", [])
    return items


class ProjectManager:
    def __init__(self, projects_dir: Optional[Path] = None):
        self.projects_dir = Path(projects_dir) if projects_dir else resolve_projects_dir()
        self.projects_dir.mkdir(parents=True, exist_ok=True)

    def _safe_dir(self, slug: str) -> Path:
        clean = slugify(slug)
        target = (self.projects_dir / clean).resolve()
        target.relative_to(self.projects_dir.resolve())
        return target

    def load_meta(self, slug: str) -> Optional[Dict[str, Any]]:
        proj_dir = self._safe_dir(slug)
        meta_path = proj_dir / META_FILENAME
        if meta_path.is_file():
            try:
                return json.loads(meta_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                pass
        if proj_dir.is_dir() and (proj_dir / "index.html").is_file():
            return {
                "slug": proj_dir.name,
                "name": proj_dir.name.replace("-", " ").replace("_", " ").title(),
                "type": "site",
                "description": "",
                "theme": {},
                "github": {},
            }
        return None

    def save_meta(self, slug: str, meta: Dict[str, Any]) -> Dict[str, Any]:
        proj_dir = self._safe_dir(slug)
        proj_dir.mkdir(parents=True, exist_ok=True)
        meta["slug"] = proj_dir.name
        meta["updated_at"] = utc_now()
        meta.setdefault("created_at", meta["updated_at"])
        meta.setdefault("github", {})
        (proj_dir / META_FILENAME).write_text(
            json.dumps(meta, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return meta

    def _compile_and_write(self, slug: str, meta: Dict[str, Any]) -> Dict[str, Any]:
        proj_dir = self._safe_dir(slug)
        proj_dir.mkdir(parents=True, exist_ok=True)
        meta["slug"] = proj_dir.name
        html_out, normalized_bp, warnings = compile_blueprint_to_html(meta)
        normalized_bp["warnings"] = warnings
        (proj_dir / "index.html").write_text(html_out, encoding="utf-8")
        return self.save_meta(proj_dir.name, normalized_bp)

    def _history_dir(self, slug: str) -> Path:
        return self._safe_dir(slug) / ".history"

    def _snapshot_version(self, slug: str):
        """Salva um snapshot leve antes de editar/trocar fotos para permitir Desfazer (últimas 10 versões)."""
        meta = self.load_meta(slug)
        if not meta:
            return
        hdir = self._history_dir(slug)
        hdir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
        (hdir / f"v_{stamp}.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        snaps = sorted(hdir.glob("v_*.json"))
        for old in snaps[:-10]:
            old.unlink(missing_ok=True)

    def history_count(self, slug: str) -> int:
        hdir = self._history_dir(slug)
        if not hdir.is_dir():
            return 0
        return len(list(hdir.glob("v_*.json")))

    def undo_project(self, slug: str) -> Dict[str, Any]:
        """Restaura a versão anterior salva em .history/ e recompila o HTML."""
        hdir = self._history_dir(slug)
        snaps = sorted(hdir.glob("v_*.json")) if hdir.is_dir() else []
        if not snaps:
            raise ValueError("Não há versões anteriores salvas para desfazer neste projeto.")
        last_snap = snaps[-1]
        prev_meta = json.loads(last_snap.read_text(encoding="utf-8"))
        last_snap.unlink(missing_ok=True)
        return self._compile_and_write(slug, prev_meta)

    def save_project_image(
        self,
        slug: str,
        image_b64: str,
        role: str = "logo",
        item_index: Optional[int] = None,
        filename: str = "photo.jpg",
    ) -> Dict[str, Any]:
        """Salva logo, capa, foto de item do cardápio ou antes/depois em assets/ e recompila."""
        meta = self.load_meta(slug)
        if not meta:
            raise FileNotFoundError(f"Projeto '{slug}' não encontrado.")

        data = image_b64.strip()
        ext = Path(filename).suffix.lower() or ".jpg"
        if "," in data and data.startswith("data:"):
            header, data = data.split(",", 1)
            if "webp" in header:
                ext = ".webp"
            elif "png" in header:
                ext = ".png"
            elif "jpeg" in header or "jpg" in header:
                ext = ".jpg"

        if ext not in (".jpg", ".jpeg", ".png", ".webp"):
            ext = ".jpg"

        raw_bytes = base64.b64decode(data)
        if len(raw_bytes) < 64:
            raise ValueError("Imagem vazia ou inválida.")
        if len(raw_bytes) > 8 * 1024 * 1024:
            raise ValueError("Imagem muito grande (máx 8 MB).")

        self._snapshot_version(slug)

        if not meta.get("sections"):
            hydrated = hydrate_blueprint(meta, prompt_hint=meta.get("name", ""))
            hydrated["github"] = meta.get("github") or {}
            hydrated["created_at"] = meta.get("created_at") or utc_now()
            meta = hydrated

        proj_dir = self._safe_dir(slug)
        assets_dir = proj_dir / "assets"
        assets_dir.mkdir(parents=True, exist_ok=True)

        clean_role = str(role or "logo").strip().lower()
        stamp = datetime.now(timezone.utc).strftime("%H%M%S")

        if clean_role == "logo":
            fname = f"logo_{stamp}{ext}"
            (assets_dir / fname).write_bytes(raw_bytes)
            meta["logo"] = f"assets/{fname}"
        elif clean_role == "cover":
            fname = f"cover_{stamp}{ext}"
            (assets_dir / fname).write_bytes(raw_bytes)
            meta["cover_image"] = f"assets/{fname}"
        elif clean_role in ("before", "after"):
            fname = f"{clean_role}_{stamp}{ext}"
            (assets_dir / fname).write_bytes(raw_bytes)
            rel_path = f"assets/{fname}"
            applied = False
            for sec in meta.get("sections", []):
                if sec.get("block") == "before_after":
                    sec.setdefault("data", {})[f"{clean_role}_image"] = rel_path
                    applied = True
                    break
            if not applied:
                meta.setdefault("sections", []).insert(
                    1,
                    {"block": "before_after", "data": {f"{clean_role}_image": rel_path}},
                )
        elif clean_role == "item":
            items = _find_menu_items_list(meta)
            idx = int(item_index or 1)
            if not items or idx < 1 or idx > len(items):
                raise ValueError("Item não encontrado no cardápio/catálogo.")
            fname = f"item_{idx}_{stamp}{ext}"
            (assets_dir / fname).write_bytes(raw_bytes)
            items[idx - 1]["image"] = f"assets/{fname}"
            meta["items"] = items
        elif clean_role == "gallery":
            idx = int(item_index or 1)
            for sec in meta.get("sections", []):
                if sec.get("block") == "gallery_portfolio":
                    gitems = sec.setdefault("data", {}).setdefault("items", [])
                    if 1 <= idx <= len(gitems):
                        fname = f"gallery_{idx}_{stamp}{ext}"
                        (assets_dir / fname).write_bytes(raw_bytes)
                        gitems[idx - 1]["image"] = f"assets/{fname}"
                        break
        else:
            raise ValueError(f"Tipo de imagem desconhecido: {clean_role}")

        return self._compile_and_write(slug, meta)

    def list_projects(self) -> List[Dict[str, Any]]:
        items = []
        if not self.projects_dir.exists():
            return items
        for entry in sorted(self.projects_dir.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
            if entry.is_dir() and (entry / "index.html").is_file():
                meta = self.load_meta(entry.name) or {}
                github = meta.get("github") or {}
                link_cfg = meta.get("link") or {}
                seo = meta.get("seo") or {}
                menu_items = _find_menu_items_list(meta) if meta.get("sections") else (meta.get("items") or [])
                items.append({
                    "slug": entry.name,
                    "name": meta.get("name") or entry.name.replace("-", " ").title(),
                    "type": meta.get("type") or "site",
                    "architecture": meta.get("architecture") or "",
                    "art_style": meta.get("art_style") or "",
                    "skills": meta.get("skills") or [],
                    "description": meta.get("description") or "",
                    "pages_url": github.get("pages_url") or "",
                    "repo": github.get("repo") or "",
                    "custom_link": link_cfg.get("repo_name") or entry.name,
                    "seo_title": seo.get("title") or meta.get("name") or entry.name,
                    "seo_description": seo.get("description") or meta.get("tagline") or "",
                    "logo": meta.get("logo") or "",
                    "cover_image": meta.get("cover_image") or "",
                    "items_summary": [
                        {"index": i + 1, "name": it.get("name", f"Item {i+1}"), "image": it.get("image", "")}
                        for i, it in enumerate(menu_items[:40]) if isinstance(it, dict)
                    ],
                    "history_count": self.history_count(entry.name),
                    "updated_at": meta.get("updated_at") or "",
                    "path": str(entry),
                })
        return items

    def create_studio_site(self, raw_args: Dict[str, Any], prompt_hint: str = "") -> Dict[str, Any]:
        """Cria um site/cardápio/landing/dashboard completo pelo Super Studio Multi-Skill."""
        final_slug = slugify(str(raw_args.get("slug") or raw_args.get("custom_link") or raw_args.get("name") or "novo-projeto"))
        existing = self.load_meta(final_slug) or {}

        bp = hydrate_blueprint(raw_args, prompt_hint=prompt_hint)
        bp["slug"] = final_slug
        if existing.get("github"):
            bp["github"] = existing["github"]
        if existing.get("created_at"):
            bp["created_at"] = existing["created_at"]
        if not bp.get("link", {}).get("repo_name"):
            bp.setdefault("link", {})["repo_name"] = final_slug

        return self._compile_and_write(final_slug, bp)

    def edit_studio_site(self, slug: str, changes: Dict[str, Any]) -> Dict[str, Any]:
        """
        Edição Cirúrgica: suporta alteração de cores, fundo, fonte, animação, som,
        layout de cardápio, itens por NOME ou ÍNDICE (1-based), adição/remoção de itens,
        adição/remoção de seções, troca de hero, e personalização de link/SEO.
        """
        meta = self.load_meta(slug)
        if not meta:
            raise FileNotFoundError(f"Projeto '{slug}' não encontrado.")

        # Salva versão anterior automaticamente para permitir Desfazer (Undo)
        self._snapshot_version(slug)

        # Se for um projeto legado da Fase 2 (sem sections), hidrata primeiro mantendo os dados
        if not meta.get("sections"):
            hydrated = hydrate_blueprint(meta, prompt_hint=meta.get("name", ""))
            hydrated["github"] = meta.get("github") or {}
            hydrated["created_at"] = meta.get("created_at") or utc_now()
            meta = hydrated

        # 1. Identidade básica
        if changes.get("name"):
            meta["name"] = str(changes["name"]).strip()
            for sec in meta.get("sections", []):
                if str(sec.get("block", "")).startswith("hero_"):
                    sec.setdefault("data", {})["headline"] = meta["name"]
        if changes.get("tagline"):
            meta["tagline"] = str(changes["tagline"]).strip()
            for sec in meta.get("sections", []):
                if str(sec.get("block", "")).startswith("hero_"):
                    sec.setdefault("data", {})["subheadline"] = meta["tagline"]
        if changes.get("whatsapp"):
            meta["whatsapp"] = str(changes["whatsapp"]).strip()

        # 2. Tema, direção de arte, background, fonte, animação e micro-sons
        theme = meta.setdefault("theme", {})
        if changes.get("art_style"):
            meta["art_style"] = str(changes["art_style"]).strip().lower()
        if changes.get("primary_color"):
            theme["primary_color"] = sanitize_color(changes["primary_color"], theme.get("primary_color", "#f97316"))
        if changes.get("secondary_color"):
            theme["secondary_color"] = sanitize_color(changes["secondary_color"], theme.get("secondary_color", "#ef4444"))
        if changes.get("bg_color"):
            theme["bg_color"] = sanitize_color(changes["bg_color"], theme.get("bg_color", "#090d16"))
        if changes.get("mode"):
            theme["mode"] = str(changes["mode"]).strip().lower()
        if changes.get("font_pair"):
            theme["font_pair"] = str(changes["font_pair"]).strip().lower()
        if changes.get("background_fx"):
            theme["background_fx"] = str(changes["background_fx"]).strip().lower()
        if changes.get("animation"):
            theme["animation"] = str(changes["animation"]).strip().lower()
        if changes.get("sound_fx") is not None:
            theme["sound_fx"] = bool(changes["sound_fx"])

        # 3. Layout do cardápio & entrega
        def _safe_float(val, fallback=0.0):
            if isinstance(val, (int, float)):
                return float(val)
            s = str(val or "").strip()
            s = s.replace(".", "").replace(",", ".") if "," in s else s
            m = re.search(r"(\d+(?:\.\d+)?)", s)
            return float(m.group(1)) if m else fallback

        if any(k in changes for k in ("menu_layout", "delivery_fee", "min_order", "eta")):
            for sec in meta.get("sections", []):
                if sec.get("block") == "menu_pro":
                    d = sec.setdefault("data", {})
                    if changes.get("menu_layout"):
                        d["layout"] = str(changes["menu_layout"]).strip().lower()
                    if changes.get("delivery_fee") is not None:
                        d["delivery_fee"] = _safe_float(changes["delivery_fee"], d.get("delivery_fee", 0.0))
                    if changes.get("min_order") is not None:
                        d["min_order"] = _safe_float(changes["min_order"], d.get("min_order", 0.0))
                    if changes.get("eta"):
                        d["eta"] = str(changes["eta"])

        # 4. Edição cirúrgica de itens (por NOME ou por POSIÇÃO 1-based!)
        menu_items = _find_menu_items_list(meta)

        if isinstance(changes.get("add_items"), list):
            for it in changes["add_items"]:
                if isinstance(it, dict) and it.get("name"):
                    menu_items.append(it)

        if changes.get("remove_item"):
            rem = changes["remove_item"]
            if isinstance(rem, int) and 1 <= rem <= len(menu_items):
                menu_items.pop(rem - 1)
            else:
                needle = str(rem).lower().strip()
                menu_items[:] = [it for it in menu_items if needle not in str(it.get("name", "")).lower()]

        # Suporta update_item_price (dict único ou lista) e update_item (mais completo)
        updates_list = []
        if isinstance(changes.get("update_item_price"), dict):
            updates_list.append(changes["update_item_price"])
        elif isinstance(changes.get("update_item_price"), list):
            updates_list.extend(x for x in changes["update_item_price"] if isinstance(x, dict))
        if isinstance(changes.get("update_item"), dict):
            updates_list.append(changes["update_item"])
        elif isinstance(changes.get("update_items"), list):
            updates_list.extend(x for x in changes["update_items"] if isinstance(x, dict))

        for upd in updates_list:
            target = None
            idx_val = upd.get("index") or upd.get("item_index") or upd.get("position")
            raw_name = str(upd.get("name") or upd.get("target") or "").strip().lower()

            # Detecta expressões posicionais em português ("primeiro", "1º", "segundo", "último")
            if idx_val is None and raw_name:
                pos_words = {
                    "primeiro": 1, "1o": 1, "1º": 1, "segundo": 2, "2o": 2, "2º": 2,
                    "terceiro": 3, "3o": 3, "3º": 3, "quarto": 4, "4o": 4, "4º": 4,
                    "quinto": 5, "5o": 5, "5º": 5, "ultimo": -1, "último": -1,
                }
                for word, num in pos_words.items():
                    if word in raw_name:
                        idx_val = num
                        break

            cat_filter = str(upd.get("category") or "").strip().lower()
            pool = [it for it in menu_items if not cat_filter or cat_filter in str(it.get("category", "")).lower()]

            if idx_val is not None and pool:
                try:
                    n = int(idx_val)
                    if n == -1:
                        target = pool[-1]
                    elif 1 <= n <= len(pool):
                        target = pool[n - 1]
                except (TypeError, ValueError):
                    pass

            if target is None and raw_name and menu_items:
                for it in pool:
                    if raw_name in str(it.get("name", "")).lower():
                        target = it
                        break
                # Fallback por palavras-chave parciais
                if target is None:
                    words = [w for w in re.findall(r"[a-zA-ZÀ-ÿ0-9]{3,}", raw_name) if w not in ("item", "hamburguer", "hambúrguer", "pizza", "prato", "produto")]
                    for it in pool:
                        iname = str(it.get("name", "")).lower()
                        if words and any(w in iname for w in words):
                            target = it
                            break

            if target is not None:
                if upd.get("new_name"):
                    target["name"] = str(upd["new_name"]).strip()
                if upd.get("price") is not None:
                    target["price"] = normalize_price(upd["price"])
                if upd.get("old_price") is not None:
                    target["old_price"] = normalize_price(upd["old_price"])
                if upd.get("desc") or upd.get("description"):
                    target["desc"] = str(upd.get("desc") or upd.get("description")).strip()
                if isinstance(upd.get("addons"), list):
                    target.setdefault("addons", []).extend(upd["addons"])
                if isinstance(upd.get("variants"), list):
                    target["variants"] = upd["variants"]

        meta["items"] = menu_items

        # 5. Manipulação de blocos / seções (trocar hero, adicionar ou remover seção)
        if changes.get("hero_style"):
            new_hero = str(changes["hero_style"]).strip().lower()
            for sec in meta.get("sections", []):
                if str(sec.get("block", "")).startswith("hero_"):
                    sec["block"] = new_hero
                    break

        if isinstance(changes.get("add_section"), dict) and changes["add_section"].get("block"):
            new_sec = {
                "block": str(changes["add_section"]["block"]).strip().lower(),
                "data": changes["add_section"].get("data") if isinstance(changes["add_section"].get("data"), dict) else {},
            }
            meta.setdefault("sections", []).append(new_sec)

        if changes.get("remove_section"):
            rem_b = str(changes["remove_section"]).strip().lower()
            meta["sections"] = [s for s in meta.get("sections", []) if str(s.get("block", "")).lower() != rem_b]

        # 6. Personalização de Link & SEO (Open Graph WhatsApp)
        if any(k in changes for k in ("custom_link", "repo_name", "seo_title", "seo_description")):
            seo = meta.setdefault("seo", {})
            link_cfg = meta.setdefault("link", {})
            if changes.get("seo_title"):
                seo["title"] = str(changes["seo_title"]).strip()
            if changes.get("seo_description"):
                seo["description"] = str(changes["seo_description"]).strip()
            if changes.get("custom_link") or changes.get("repo_name"):
                link_cfg["repo_name"] = slugify(str(changes.get("custom_link") or changes.get("repo_name")))

        updated = self._compile_and_write(slug, meta)

        # 7. Substituições diretas de texto se solicitadas
        if isinstance(changes.get("replacements"), list):
            index_path = self._safe_dir(slug) / "index.html"
            if index_path.is_file():
                txt = index_path.read_text(encoding="utf-8")
                for rep in changes["replacements"]:
                    if isinstance(rep, dict) and rep.get("old"):
                        txt = txt.replace(str(rep["old"]), str(rep.get("new", "")))
                index_path.write_text(txt, encoding="utf-8")

        return updated

    def clone_project(self, source_slug: str, new_name: str, overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Clona o design/estrutura de um projeto aprovado adaptando para um novo cliente."""
        src = self.load_meta(source_slug)
        if not src:
            raise FileNotFoundError(f"Projeto de origem '{source_slug}' não encontrado.")

        new_slug = slugify(new_name)
        cloned = copy.deepcopy(src)
        cloned["slug"] = new_slug
        cloned["name"] = new_name
        cloned["github"] = {}
        cloned["created_at"] = utc_now()
        cloned.setdefault("link", {})["repo_name"] = new_slug
        cloned.setdefault("seo", {})["title"] = f"{new_name} • Oficial"

        # Remove fotos locais específicas do cliente anterior para evitar imagens quebradas
        for img_key in ("logo", "cover_image"):
            if str(cloned.get(img_key) or "").startswith("assets/"):
                cloned[img_key] = ""
        for it in cloned.get("items") or []:
            if isinstance(it, dict) and str(it.get("image") or "").startswith("assets/"):
                it["image"] = ""

        for sec in cloned.get("sections") or []:
            if not isinstance(sec, dict):
                continue
            sdata = sec.setdefault("data", {})
            if str(sec.get("block", "")).startswith("hero_"):
                sdata["headline"] = new_name
            for k in ("before_image", "after_image"):
                if str(sdata.get(k) or "").startswith("assets/"):
                    sdata[k] = ""
            if isinstance(sdata.get("items"), list):
                for it in sdata["items"]:
                    if isinstance(it, dict) and str(it.get("image") or "").startswith("assets/"):
                        it["image"] = ""

        self._compile_and_write(new_slug, cloned)
        if overrides:
            return self.edit_studio_site(new_slug, overrides)
        return self.load_meta(new_slug) or cloned

    def configure_link(
        self,
        slug: str,
        custom_repo_name: Optional[str] = None,
        seo_title: Optional[str] = None,
        seo_description: Optional[str] = None,
    ) -> Dict[str, Any]:
        return self.edit_studio_site(slug, {
            "custom_link": custom_repo_name,
            "seo_title": seo_title,
            "seo_description": seo_description,
        })

    def delete_project(self, slug: str) -> bool:
        proj_dir = self._safe_dir(slug)
        if not proj_dir.is_dir() or proj_dir == self.projects_dir.resolve():
            return False
        shutil.rmtree(proj_dir)
        return True

    def export_zip(self, slug: str) -> bytes:
        proj_dir = self._safe_dir(slug)
        if not proj_dir.is_dir():
            raise FileNotFoundError(f"Projeto '{slug}' não encontrado.")
        return build_project_zip_bytes(proj_dir)

    def update_github_meta(self, slug: str, github_info: Dict[str, Any]) -> Dict[str, Any]:
        meta = self.load_meta(slug) or {"slug": slugify(slug), "name": slug}
        gh = meta.setdefault("github", {})
        gh.update(github_info)
        gh["last_deployed_at"] = utc_now()
        # Recompila para atualizar a meta tag og:url com o link oficial do GitHub Pages
        if meta.get("sections"):
            return self._compile_and_write(slug, meta)
        return self.save_meta(slug, meta)
