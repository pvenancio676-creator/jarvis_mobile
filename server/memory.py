#!/usr/bin/env python3
"""
J.A.R.V.I.S. Mobile - Super Memória (SQLite nativo)
3 camadas:
  1. Memória de Perfil (fatos permanentes sobre o usuário/negócio)
  2. Memória de Curto/Médio Prazo (mensagens recentes + resumo automático)
  3. Memória Longa Pesquisável (FTS5 com fallback seguro para LIKE)
"""

import os
import re
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("JARVIS_DATA_DIR", str(BASE_DIR / "data")))
DB_PATH = DATA_DIR / "jarvis_memory.db"

STOPWORDS_PT = {
    "a", "o", "as", "os", "um", "uma", "uns", "umas", "de", "do", "da", "dos", "das",
    "em", "no", "na", "nos", "nas", "por", "para", "com", "sem", "sobre", "entre",
    "e", "ou", "mas", "que", "se", "como", "qual", "quais", "quando", "onde", "porque",
    "eu", "voce", "você", "ele", "ela", "nos", "nós", "meu", "minha", "seu", "sua",
    "isso", "isto", "esse", "essa", "aquele", "aquela", "aqui", "ali", "la", "lá",
    "jarvis", "oi", "ola", "olá", "fala", "pode", "quero", "faz", "fazer", "cria",
    "criar", "pra", "pro", "tudo", "mais", "muito", "bem", "bom", "sim", "nao", "não",
    "foi", "era", "esta", "está", "estou", "tem", "ter", "vai", "vou", "ser", "sao", "são",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


class MemoryStore:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._fts_enabled = False
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._lock, self._connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS profile (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_messages_session
                ON messages(session_id, id)
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS summaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    up_to_msg_id INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS clients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    business TEXT NOT NULL DEFAULT '',
                    whatsapp TEXT NOT NULL DEFAULT '',
                    project_slug TEXT NOT NULL DEFAULT '',
                    site_url TEXT NOT NULL DEFAULT '',
                    price REAL NOT NULL DEFAULT 0,
                    recurring REAL NOT NULL DEFAULT 0,
                    status TEXT NOT NULL DEFAULT 'negotiating',
                    renewal_date TEXT NOT NULL DEFAULT '',
                    notes TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS custom_styles (
                    name TEXT PRIMARY KEY,
                    art_style TEXT NOT NULL DEFAULT 'food_vibrante',
                    design_engine TEXT NOT NULL DEFAULT 'default',
                    theme_json TEXT NOT NULL DEFAULT '{}',
                    updated_at TEXT NOT NULL
                )
            """)

            # Tenta habilitar FTS5 (busca textual super rápida). Se não houver suporte na build, usa fallback LIKE.
            try:
                conn.execute("""
                    CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts
                    USING fts5(content, message_id UNINDEXED, session_id UNINDEXED, role UNINDEXED)
                """)
                self._fts_enabled = True
            except sqlite3.OperationalError:
                self._fts_enabled = False

            conn.commit()

    # ---- Sessão ativa ----

    def get_active_session_id(self) -> str:
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT value FROM meta WHERE key = 'active_session_id'").fetchone()
            if row and row["value"]:
                return row["value"]
            sid = datetime.now(timezone.utc).strftime("sess_%Y%m%d_%H%M%S")
            conn.execute(
                "INSERT OR REPLACE INTO meta(key, value) VALUES ('active_session_id', ?)",
                (sid,),
            )
            conn.commit()
            return sid

    def start_new_session(self) -> str:
        sid = datetime.now(timezone.utc).strftime("sess_%Y%m%d_%H%M%S_%f")
        with self._lock, self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO meta(key, value) VALUES ('active_session_id', ?)",
                (sid,),
            )
            conn.commit()
        return sid

    # ---- Camada 1: Memória de Perfil ----

    def set_profile_fact(self, key: str, value: str):
        clean_key = re.sub(r"\s+", "_", key.strip().lower())[:60]
        clean_val = value.strip()[:500]
        if not clean_key or not clean_val:
            return
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO profile(key, value, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at
                """,
                (clean_key, clean_val, utc_now()),
            )
            conn.commit()

    def delete_profile_fact(self, key: str) -> bool:
        with self._lock, self._connect() as conn:
            cur = conn.execute("DELETE FROM profile WHERE key = ?", (key.strip().lower(),))
            conn.commit()
            return cur.rowcount > 0

    def get_profile(self) -> List[Dict[str, str]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT key, value, updated_at FROM profile ORDER BY updated_at DESC"
            ).fetchall()
            return [dict(r) for r in rows]

    # ---- Camada 2: Mensagens & Resumos ----

    def add_message(self, session_id: str, role: str, content: str) -> int:
        now = utc_now()
        with self._lock, self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO messages(session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
                (session_id, role, content, now),
            )
            msg_id = cur.lastrowid
            if self._fts_enabled:
                try:
                    conn.execute(
                        "INSERT INTO messages_fts(content, message_id, session_id, role) VALUES (?, ?, ?, ?)",
                        (content, msg_id, session_id, role),
                    )
                except sqlite3.OperationalError:
                    pass
            conn.commit()
            return int(msg_id)

    def get_recent_messages(self, session_id: str, limit: int = 10) -> List[Dict]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, role, content, created_at
                FROM messages
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
            return [dict(r) for r in reversed(rows)]

    def get_latest_summary(self, session_id: str) -> Optional[Dict]:
        with self._lock, self._connect() as conn:
            row = conn.execute(
                """
                SELECT id, summary, up_to_msg_id, created_at
                FROM summaries
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT 1
                """,
                (session_id,),
            ).fetchone()
            return dict(row) if row else None

    def get_messages_to_summarize(
        self,
        session_id: str,
        keep_recent: int = 6,
        min_batch: int = 6,
    ) -> Optional[Dict]:
        """Retorna mensagens mais antigas ainda não resumidas se houver volume suficiente."""
        with self._lock, self._connect() as conn:
            all_rows = conn.execute(
                "SELECT id, role, content FROM messages WHERE session_id = ? ORDER BY id ASC",
                (session_id,),
            ).fetchall()
            if len(all_rows) <= keep_recent + min_batch:
                return None

            latest = conn.execute(
                "SELECT summary, up_to_msg_id FROM summaries WHERE session_id = ? ORDER BY id DESC LIMIT 1",
                (session_id,),
            ).fetchone()
            last_id = latest["up_to_msg_id"] if latest else 0
            cutoff_index = len(all_rows) - keep_recent
            candidates = [dict(r) for r in all_rows[:cutoff_index] if r["id"] > last_id]
            if len(candidates) < min_batch:
                return None

            return {
                "previous_summary": latest["summary"] if latest else "",
                "messages": candidates,
                "up_to_msg_id": candidates[-1]["id"],
            }

    def save_summary(self, session_id: str, summary: str, up_to_msg_id: int):
        clean = summary.strip()[:1200]
        if not clean:
            return
        with self._lock, self._connect() as conn:
            conn.execute(
                "INSERT INTO summaries(session_id, summary, up_to_msg_id, created_at) VALUES (?, ?, ?, ?)",
                (session_id, clean, up_to_msg_id, utc_now()),
            )
            conn.commit()

    # ---- Camada 3: Busca na Memória Longa ----

    def _extract_keywords(self, text: str) -> List[str]:
        tokens = re.findall(r"[a-zA-ZÀ-ÿ0-9_-]{3,}", text.lower())
        keywords = []
        seen = set()
        for t in tokens:
            if t not in STOPWORDS_PT and t not in seen:
                seen.add(t)
                keywords.append(t)
        return keywords[:6]

    def search_long_term(
        self,
        query: str,
        exclude_ids: Optional[List[int]] = None,
        limit: int = 4,
    ) -> List[Dict]:
        keywords = self._extract_keywords(query)
        if not keywords:
            return []

        exclude_set = set(exclude_ids or [])
        results = []

        with self._lock, self._connect() as conn:
            if self._fts_enabled:
                fts_query = " OR ".join(f'"{k}"' for k in keywords)
                try:
                    rows = conn.execute(
                        """
                        SELECT m.id, m.role, m.content, m.created_at
                        FROM messages_fts f
                        JOIN messages m ON m.id = f.message_id
                        WHERE messages_fts MATCH ?
                        ORDER BY rank
                        LIMIT ?
                        """,
                        (fts_query, limit + len(exclude_set) + 4),
                    ).fetchall()
                    for r in rows:
                        if r["id"] not in exclude_set:
                            results.append(dict(r))
                            if len(results) >= limit:
                                return results
                    return results
                except sqlite3.OperationalError:
                    pass

            # Fallback LIKE
            like_clauses = " OR ".join("LOWER(content) LIKE ?" for _ in keywords)
            params = [f"%{k}%" for k in keywords]
            rows = conn.execute(
                f"""
                SELECT id, role, content, created_at
                FROM messages
                WHERE {like_clauses}
                ORDER BY id DESC
                LIMIT ?
                """,
                (*params, limit + len(exclude_set) + 4),
            ).fetchall()
            for r in rows:
                if r["id"] not in exclude_set:
                    results.append(dict(r))
                    if len(results) >= limit:
                        break
        return results

    # ---- Camada 4: Mini-CRM de Clientes ----

    def _parse_money(self, val) -> float:
        if isinstance(val, (int, float)):
            return float(val)
        s = str(val or "0")
        m = re.search(r"(\d+[.,]?\d*)", s.replace(".", "").replace(",", ".") if "," in s else s)
        return float(m.group(1)) if m else 0.0

    def upsert_client(
        self,
        name: str,
        business: str = "",
        whatsapp: str = "",
        project_slug: str = "",
        site_url: str = "",
        price=0,
        recurring=0,
        status: str = "negotiating",
        renewal_date: str = "",
        notes: str = "",
        client_id: Optional[int] = None,
    ) -> Dict:
        now = utc_now()
        clean_name = name.strip()[:120]
        clean_bus = business.strip()[:120]
        clean_wa = re.sub(r"\D+", "", str(whatsapp or ""))[:20]
        clean_status = str(status or "negotiating").strip().lower()
        if clean_status not in ("lead", "negotiating", "closed", "delivered"):
            clean_status = "negotiating"
        price_f = self._parse_money(price)
        rec_f = self._parse_money(recurring)

        with self._lock, self._connect() as conn:
            existing = None
            if client_id:
                existing = conn.execute("SELECT * FROM clients WHERE id = ?", (int(client_id),)).fetchone()
            elif clean_bus:
                existing = conn.execute(
                    "SELECT * FROM clients WHERE LOWER(business) = LOWER(?) OR LOWER(name) = LOWER(?) LIMIT 1",
                    (clean_bus, clean_name),
                ).fetchone()
            else:
                existing = conn.execute(
                    "SELECT * FROM clients WHERE LOWER(name) = LOWER(?) LIMIT 1",
                    (clean_name,),
                ).fetchone()

            if existing:
                cid = existing["id"]
                conn.execute(
                    """
                    UPDATE clients SET
                      name=?, business=?, whatsapp=?, project_slug=?, site_url=?,
                      price=?, recurring=?, status=?, renewal_date=?, notes=?, updated_at=?
                    WHERE id=?
                    """,
                    (
                        clean_name or existing["name"],
                        clean_bus or existing["business"],
                        clean_wa or existing["whatsapp"],
                        project_slug or existing["project_slug"],
                        site_url or existing["site_url"],
                        price_f if price not in (None, "", 0) else existing["price"],
                        rec_f if recurring not in (None, "", 0) else existing["recurring"],
                        clean_status,
                        renewal_date or existing["renewal_date"],
                        notes or existing["notes"],
                        now,
                        cid,
                    ),
                )
            else:
                cur = conn.execute(
                    """
                    INSERT INTO clients(
                      name, business, whatsapp, project_slug, site_url,
                      price, recurring, status, renewal_date, notes, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        clean_name, clean_bus, clean_wa, project_slug, site_url,
                        price_f, rec_f, clean_status, renewal_date, notes, now, now,
                    ),
                )
                cid = cur.lastrowid
            conn.commit()
            row = conn.execute("SELECT * FROM clients WHERE id = ?", (cid,)).fetchone()
            return dict(row)

    def list_clients(self, status: Optional[str] = None) -> List[Dict]:
        with self._lock, self._connect() as conn:
            if status:
                rows = conn.execute(
                    "SELECT * FROM clients WHERE status = ? ORDER BY updated_at DESC",
                    (status.strip().lower(),),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM clients ORDER BY updated_at DESC").fetchall()
            return [dict(r) for r in rows]

    def delete_client(self, client_id: int) -> bool:
        with self._lock, self._connect() as conn:
            cur = conn.execute("DELETE FROM clients WHERE id = ?", (int(client_id),))
            conn.commit()
            return cur.rowcount > 0

    def get_crm_summary(self) -> Dict:
        clients = self.list_clients()
        closed_total = sum(c["price"] for c in clients if c["status"] in ("closed", "delivered"))
        negotiating_total = sum(c["price"] for c in clients if c["status"] in ("lead", "negotiating"))
        mrr_total = sum(c["recurring"] for c in clients if c["status"] in ("closed", "delivered"))
        return {
            "total_clients": len(clients),
            "closed_total": round(closed_total, 2),
            "negotiating_total": round(negotiating_total, 2),
            "mrr_total": round(mrr_total, 2),
        }

    # ---- Camada 5: Estilos Próprios Salvos ("Ensinar o Jarvis") ----

    def save_custom_style(self, name: str, art_style: str, design_engine: str, theme: Dict) -> Dict:
        import json as _json
        clean_name = re.sub(r"\s+", " ", name.strip())[:60]
        if not clean_name:
            raise ValueError("Informe um nome para o estilo.")
        now = utc_now()
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO custom_styles(name, art_style, design_engine, theme_json, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                  art_style=excluded.art_style,
                  design_engine=excluded.design_engine,
                  theme_json=excluded.theme_json,
                  updated_at=excluded.updated_at
                """,
                (clean_name.lower(), art_style or "food_vibrante", design_engine or "default", _json.dumps(theme or {}, ensure_ascii=False), now),
            )
            conn.commit()
        return {"name": clean_name.lower(), "art_style": art_style, "design_engine": design_engine, "theme": theme or {}, "updated_at": now}

    def get_custom_style(self, name: str) -> Optional[Dict]:
        import json as _json
        needle = re.sub(r"\s+", " ", (name or "").strip().lower())
        if not needle:
            return None
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM custom_styles WHERE name = ?", (needle,)).fetchone()
            if not row:
                row = conn.execute("SELECT * FROM custom_styles WHERE name LIKE ? LIMIT 1", (f"%{needle}%",)).fetchone()
            if not row:
                return None
            return {
                "name": row["name"],
                "art_style": row["art_style"],
                "design_engine": row["design_engine"],
                "theme": _json.loads(row["theme_json"] or "{}"),
                "updated_at": row["updated_at"],
            }

    def list_custom_styles(self) -> List[Dict]:
        import json as _json
        with self._lock, self._connect() as conn:
            rows = conn.execute("SELECT * FROM custom_styles ORDER BY updated_at DESC").fetchall()
            out = []
            for r in rows:
                out.append({
                    "name": r["name"],
                    "art_style": r["art_style"],
                    "design_engine": r["design_engine"],
                    "theme": _json.loads(r["theme_json"] or "{}"),
                    "updated_at": r["updated_at"],
                })
            return out

    def delete_custom_style(self, name: str) -> bool:
        with self._lock, self._connect() as conn:
            cur = conn.execute("DELETE FROM custom_styles WHERE name = ?", ((name or "").strip().lower(),))
            conn.commit()
            return cur.rowcount > 0

    def get_stats(self) -> Dict:
        with self._lock, self._connect() as conn:
            total_msgs = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
            total_facts = conn.execute("SELECT COUNT(*) FROM profile").fetchone()[0]
            total_summaries = conn.execute("SELECT COUNT(*) FROM summaries").fetchone()[0]
            total_clients = conn.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
            total_styles = conn.execute("SELECT COUNT(*) FROM custom_styles").fetchone()[0]
            return {
                "total_messages": total_msgs,
                "total_profile_facts": total_facts,
                "total_summaries": total_summaries,
                "total_clients": total_clients,
                "total_styles": total_styles,
                "fts_enabled": self._fts_enabled,
                "db_path": str(self.db_path),
            }
