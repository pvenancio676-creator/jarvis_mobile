#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - Leitor OCR Local (Tesseract PT-BR)
Extrai texto de prints de cardápios, fotos de menus impressos, tabelas de preço
e conversas do WhatsApp 100% offline no Termux.
"""

import base64
import re
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from typing import Any, Dict, List

_OCR_STATUS_LOCK = threading.Lock()
_OCR_STATUS_CACHE: Dict[str, Any] = {"ts": 0.0, "value": None}
_OCR_STATUS_TTL = 120.0


def get_ocr_status(force: bool = False) -> Dict[str, Any]:
    """Verifica se o Tesseract está instalado e quais idiomas estão disponíveis (com cache TTL)."""
    now = time.monotonic()
    with _OCR_STATUS_LOCK:
        if not force and _OCR_STATUS_CACHE["value"] is not None and (now - _OCR_STATUS_CACHE["ts"]) < _OCR_STATUS_TTL:
            return dict(_OCR_STATUS_CACHE["value"])

    tess = shutil.which("tesseract")
    if not tess:
        result = {
            "available": False,
            "has_portuguese": False,
            "langs": [],
            "message": "Tesseract OCR não instalado. Rode 'jarvis-update' no Termux.",
        }
    else:
        langs: List[str] = []
        try:
            res = subprocess.run([tess, "--list-langs"], capture_output=True, text=True, timeout=8)
            for line in (res.stdout + "\n" + res.stderr).splitlines():
                clean = line.strip()
                if clean and not clean.lower().startswith("list of") and " " not in clean:
                    langs.append(clean)
        except Exception:
            pass

        has_por = "por" in langs
        result = {
            "available": True,
            "has_portuguese": has_por,
            "langs": langs,
            "message": "OCR PT-BR pronto (Tesseract)" if has_por else "Tesseract ativo (idioma padrão)",
        }

    with _OCR_STATUS_LOCK:
        _OCR_STATUS_CACHE["ts"] = time.monotonic()
        _OCR_STATUS_CACHE["value"] = result
    return dict(result)


def _clean_ocr_text(raw: str) -> str:
    lines = []
    for line in (raw or "").splitlines():
        cleaned = re.sub(r"[ \t]+", " ", line).strip()
        if cleaned:
            lines.append(cleaned)
    return "\n".join(lines)


def _extract_menu_hints(text: str) -> Dict[str, Any]:
    """Detecta itens com preço (R$ XX,XX) e telefones para ajudar o Qwen 3B a acertar 100%."""
    detected_items = []
    price_pattern = re.compile(r"(?:R\$\s*)?(\d{1,3}(?:[.,]\d{2}))", re.IGNORECASE)
    for line in text.splitlines():
        m = price_pattern.search(line)
        if m:
            price = "R$ " + m.group(1).replace(".", ",")
            name_part = line[: m.start()].strip(" .-–—|:")
            if len(name_part) >= 2:
                detected_items.append({"name": name_part[:80], "price": price})

    phones = re.findall(r"(?:\+?55\s*)?(?:\(?\d{2}\)?\s*)?9?\d{4}[-\s]?\d{4}", text)
    return {
        "detected_items_count": len(detected_items),
        "detected_items": detected_items[:40],
        "phones": phones[:3],
    }


def extract_text_from_base64(image_b64: str, filename: str = "print.png") -> Dict[str, Any]:
    """Decodifica imagem base64 (ou data URL) e extrai texto com Tesseract."""
    status = get_ocr_status()
    if not status["available"]:
        raise RuntimeError(status["message"])

    data = image_b64.strip()
    ext = Path(filename).suffix.lower() or ".png"
    if "," in data and data.startswith("data:"):
        header, data = data.split(",", 1)
        if "jpeg" in header or "jpg" in header:
            ext = ".jpg"
        elif "webp" in header:
            ext = ".webp"
        elif "png" in header:
            ext = ".png"

    try:
        raw_bytes = base64.b64decode(data)
    except Exception as exc:
        raise ValueError(f"Imagem inválida (base64): {exc}")

    if len(raw_bytes) < 64:
        raise ValueError("Arquivo de imagem vazio ou corrompido.")
    if len(raw_bytes) > 15 * 1024 * 1024:
        raise ValueError("Imagem muito grande (máximo 15 MB).")

    with tempfile.TemporaryDirectory(prefix="jarvis_ocr_") as tmp:
        img_path = Path(tmp) / f"input{ext}"
        img_path.write_bytes(raw_bytes)

        lang_args = ["-l", "por"] if status["has_portuguese"] else []
        cmd = ["tesseract", str(img_path), "stdout", *lang_args, "--psm", "6"]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)

        if res.returncode != 0 and lang_args:
            # Fallback sem flag -l caso o tessdata por tenha algum problema
            res = subprocess.run(
                ["tesseract", str(img_path), "stdout", "--psm", "6"],
                capture_output=True,
                text=True,
                timeout=45,
            )

        if res.returncode != 0:
            raise RuntimeError(f"Falha no Tesseract OCR: {res.stderr.strip()[:200]}")

        cleaned = _clean_ocr_text(res.stdout)
        hints = _extract_menu_hints(cleaned)
        return {
            "ok": True,
            "text": cleaned,
            "lines": len(cleaned.splitlines()) if cleaned else 0,
            "hints": hints,
            "lang_used": "por" if status["has_portuguese"] else "default",
        }
