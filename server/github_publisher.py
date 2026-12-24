#!/usr/bin/env python3
"""
J.A.R.V.I.S. Mobile - Publicador Seguro de Git & GitHub Pages
Lê a ficha técnica jarvis_project.json e executa o fluxo git/gh de forma determinística
usando um diretório de staging interno (ext4 do Termux) para evitar erros de permissão no /sdcard.
"""

import json
import os
import shutil
import subprocess
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, Optional

from projects import META_FILENAME, ProjectManager, slugify

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("JARVIS_DATA_DIR", str(BASE_DIR / "data")))
STAGING_ROOT = DATA_DIR / "git_staging"

_GH_STATUS_LOCK = threading.Lock()
_GH_STATUS_CACHE: Dict[str, Any] = {"ts": 0.0, "value": None}
_GH_STATUS_TTL = 120.0


def _run(cmd, cwd: Optional[Path] = None, timeout: int = 90) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def get_github_status(force: bool = False) -> Dict[str, Any]:
    """Verifica se o GitHub CLI (gh) está instalado e autenticado (com cache TTL de 120s)."""
    now = time.monotonic()
    with _GH_STATUS_LOCK:
        if not force and _GH_STATUS_CACHE["value"] is not None and (now - _GH_STATUS_CACHE["ts"]) < _GH_STATUS_TTL:
            return dict(_GH_STATUS_CACHE["value"])

    if not shutil.which("gh"):
        result = {
            "installed": False,
            "authenticated": False,
            "username": "",
            "message": "GitHub CLI (gh) não instalado. Rode 'jarvis-update' no Termux.",
        }
    else:
        try:
            res = _run(["gh", "api", "user", "--jq", ".login"], timeout=10)
            if res.returncode == 0 and res.stdout.strip():
                result = {
                    "installed": True,
                    "authenticated": True,
                    "username": res.stdout.strip(),
                    "message": f"Conectado como @{res.stdout.strip()}",
                }
            else:
                result = {
                    "installed": True,
                    "authenticated": False,
                    "username": "",
                    "message": "GitHub não conectado. Rode 'jarvis-github' no Termux para autenticar.",
                }
        except (subprocess.TimeoutExpired, OSError):
            result = {
                "installed": True,
                "authenticated": False,
                "username": "",
                "message": "Sem conexão para verificar GitHub agora (tente novamente online).",
            }

    with _GH_STATUS_LOCK:
        _GH_STATUS_CACHE["ts"] = time.monotonic()
        _GH_STATUS_CACHE["value"] = result
    return dict(result)


def _sync_project_to_staging(project_dir: Path, staging_dir: Path):
    """Copia os arquivos do site para a pasta de staging sem apagar o .git."""
    staging_dir.mkdir(parents=True, exist_ok=True)

    # Remove arquivos antigos do staging (exceto .git)
    for item in staging_dir.iterdir():
        if item.name == ".git":
            continue
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()

    # Copia arquivos atualizados do projeto (incluindo assets/, ignorando .git e .history)
    for item in project_dir.iterdir():
        if item.name in (".git", ".history", ".jarvis_write_test"):
            continue
        dest = staging_dir / item.name
        if item.is_dir():
            shutil.copytree(item, dest)
        else:
            shutil.copy2(item, dest)


def publish_to_github_pages(
    project_manager: ProjectManager,
    slug: str,
    repo_name: Optional[str] = None,
    commit_message: str = "Atualização publicada pelo J.A.R.V.I.S. Mobile",
    on_step: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    """Cria/atualiza repositório público no GitHub e ativa o GitHub Pages automaticamente."""
    emit = on_step or (lambda _msg: None)

    clean_slug = slugify(slug)
    meta = project_manager.load_meta(clean_slug)
    if not meta:
        raise FileNotFoundError(f"Projeto '{clean_slug}' não encontrado.")

    project_dir = project_manager.projects_dir / clean_slug
    if not (project_dir / "index.html").is_file():
        raise FileNotFoundError(f"O projeto '{clean_slug}' não possui index.html.")

    emit("Verificando conexão com o GitHub...")
    gh_status = get_github_status(force=True)
    if not gh_status["authenticated"]:
        raise RuntimeError(gh_status["message"])

    owner = gh_status["username"]
    gh_meta = meta.get("github") or {}
    link_meta = meta.get("link") or {}

    desired_custom = slugify(repo_name) if repo_name else (slugify(link_meta["repo_name"]) if link_meta.get("repo_name") else "")
    existing_full_repo = gh_meta.get("repo") or ""

    if desired_custom and (not existing_full_repo or existing_full_repo.split("/", 1)[-1] != desired_custom):
        target_repo = desired_custom
    elif existing_full_repo and "/" in existing_full_repo:
        owner, target_repo = existing_full_repo.split("/", 1)
    else:
        target_repo = clean_slug

    full_repo = f"{owner}/{target_repo}"
    branch = gh_meta.get("branch") or "main"
    staging_dir = STAGING_ROOT / clean_slug

    emit("Preparando arquivos para envio seguro...")
    _sync_project_to_staging(project_dir, staging_dir)

    # Garante autenticação do git via gh
    _run(["gh", "auth", "setup-git"], timeout=20)

    # Inicializa repositório git no staging se ainda não existir
    if not (staging_dir / ".git").is_dir():
        init_res = _run(["git", "init", "-b", branch], cwd=staging_dir)
        if init_res.returncode != 0:
            _run(["git", "init"], cwd=staging_dir)
            _run(["git", "checkout", "-B", branch], cwd=staging_dir)

    # Configura identidade git local para nunca falhar no commit
    _run(["git", "config", "user.name", owner], cwd=staging_dir)
    _run(["git", "config", "user.email", f"{owner}@users.noreply.github.com"], cwd=staging_dir)

    # Adiciona e faz commit se houver alterações
    _run(["git", "add", "-A"], cwd=staging_dir)
    status_res = _run(["git", "status", "--porcelain"], cwd=staging_dir)
    if status_res.stdout.strip():
        emit("Registrando versão no Git...")
        commit_res = _run(["git", "commit", "-m", commit_message], cwd=staging_dir)
        if commit_res.returncode != 0:
            raise RuntimeError(f"Falha ao fazer commit: {commit_res.stderr.strip()}")

    # Verifica se o repositório remoto já existe no GitHub
    emit(f"Verificando repositório {full_repo}...")
    view_res = _run(["gh", "repo", "view", full_repo, "--json", "name"], timeout=20)
    repo_url = f"https://github.com/{full_repo}.git"

    if view_res.returncode != 0:
        emit(f"Criando repositório público {full_repo}...")
        desc = meta.get("description") or f"Site publicado via J.A.R.V.I.S. Mobile ({meta.get('name', clean_slug)})"
        create_res = _run(
            ["gh", "repo", "create", full_repo, "--public", "--description", desc],
            cwd=staging_dir,
            timeout=30,
        )
        if create_res.returncode != 0:
            raise RuntimeError(f"Erro ao criar repositório no GitHub: {create_res.stderr.strip()}")

    # Configura remote origin
    remote_check = _run(["git", "remote", "get-url", "origin"], cwd=staging_dir)
    if remote_check.returncode == 0:
        _run(["git", "remote", "set-url", "origin", repo_url], cwd=staging_dir)
    else:
        _run(["git", "remote", "add", "origin", repo_url], cwd=staging_dir)

    # Push para o GitHub
    emit("Enviando site para o GitHub...")
    push_res = _run(["git", "push", "-u", "origin", branch, "--force-with-lease"], cwd=staging_dir, timeout=60)
    if push_res.returncode != 0:
        # Fallback se o repo remoto foi inicializado vazio/divergente na primeira vez
        push_res = _run(["git", "push", "-u", "origin", branch, "--force"], cwd=staging_dir, timeout=60)
        if push_res.returncode != 0:
            raise RuntimeError(f"Falha ao enviar arquivos (git push): {push_res.stderr.strip()}")

    # Ativa o GitHub Pages automaticamente na branch main (pasta raiz /)
    emit("Ativando GitHub Pages...")
    pages_res = _run(
        [
            "gh", "api", "-X", "POST", f"repos/{full_repo}/pages",
            "-f", "build_type=legacy",
            "-f", f"source[branch]={branch}",
            "-f", "source[path]=/",
        ],
        timeout=25,
    )

    pages_url = f"https://{owner}.github.io/{target_repo}/"
    if pages_res.returncode == 0 and pages_res.stdout.strip():
        try:
            data = json.loads(pages_res.stdout)
            pages_url = data.get("html_url") or pages_url
        except json.JSONDecodeError:
            pass
    else:
        # Se já estava ativo (HTTP 409), consulta o link oficial
        get_pages = _run(["gh", "api", f"repos/{full_repo}/pages", "--jq", ".html_url"], timeout=20)
        if get_pages.returncode == 0 and get_pages.stdout.strip():
            pages_url = get_pages.stdout.strip()

    # Atualiza ficha técnica jarvis_project.json
    emit("Atualizando ficha técnica do projeto...")
    updated_meta = project_manager.update_github_meta(
        clean_slug,
        {
            "repo": full_repo,
            "repo_url": f"https://github.com/{full_repo}",
            "branch": branch,
            "pages_url": pages_url,
        },
    )

    # Sincroniza a ficha técnica atualizada também no staging para ficar consistente
    if (project_dir / META_FILENAME).is_file():
        shutil.copy2(project_dir / META_FILENAME, staging_dir / META_FILENAME)

    return {
        "ok": True,
        "slug": clean_slug,
        "repo": full_repo,
        "repo_url": f"https://github.com/{full_repo}",
        "pages_url": pages_url,
        "meta": updated_meta,
    }
