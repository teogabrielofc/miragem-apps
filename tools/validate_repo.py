#!/usr/bin/env python3
"""Validador local/CI do catalogo Miragem Apps (Python 3, apenas stdlib).

Uso:
    python3 tools/validate_repo.py
    python3 tools/validate_repo.py --root /caminho/do/repo
    python3 tools/validate_repo.py --check-pr --base origin/main

Valida index.json (schema 1) e pacotes locais em packages/:
- campos obrigatorios, tipos, ids validos/unicos;
- URL relativa confinada ao repo, arquivo existe, size/md5 conferem;
- URL externa https:// (conteudo NAO e baixado nem validado pelo CI);
- ZIP: manifest na raiz, title nao vazio, sem path traversal/symlink/duplicados,
  kind == "ndk" coerente com ndk_app_path existente no pacote.

No modo --check-pr tambem compara o diff com a branch base (git) e avisa
arquivos fora do escopo tipico, cobrando coerencia entre packages/ e index.json.

Saida: codigo 0 se nao houver erros; 1 se houver erros. Avisos nao reprovam.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import unicodedata
import zipfile
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urlsplit

ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,63}$")
MD5_RE = re.compile(r"^[0-9a-f]{32}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PACKAGE_RE = re.compile(r"^[A-Za-z0-9._-]+\.zip$")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
SLOT_RE = re.compile(r"^\d{3,9}$")

ALLOWED_KINDS = {"ndk", "app"}
MAX_ZIP_BYTES = 32 * 1024 * 1024  # limite de upload do miragemd
MAX_UNCOMPRESSED_BYTES = 128 * 1024 * 1024

TEXT_FIELDS = (
    "id",
    "name",
    "subtitle",
    "description",
    "warning",
    "version",
    "kind",
    "package",
    "url",
    "md5",
    "target",
    "target_hint",
    "entry",
    "author",
    "license",
    "source",
    "repo",
    "homepage",
)
BOOL_FIELDS = ("experimental", "requires_root")
REQUIRED_APP_TEXT = ("id", "name", "description", "warning", "version", "kind", "target")
REQUIRED_APP_BOOL = ("experimental", "requires_root")
EXPERIMENTAL_HINTS = (
    "experimental",
    "poc",
    "ruim",
    "prototipo",
    "protótipo",
    "instavel",
    "instável",
)


class Validator:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self._zip_cache: Dict[Path, Dict[str, Any]] = {}
        self.apps_checked = 0
        self.local_packages_checked: Set[str] = set()
        self.external_apps: List[str] = []

    # ------------------------------------------------------------------ utils
    def err(self, msg: str, prefix: str = "") -> None:
        self.errors.append(f"{prefix}{msg}" if prefix else msg)

    def warn(self, msg: str, prefix: str = "") -> None:
        self.warnings.append(f"{prefix}{msg}" if prefix else msg)

    @staticmethod
    def is_nonempty_str(value: Any) -> bool:
        return isinstance(value, str) and bool(value.strip())

    # ------------------------------------------------------------- index.json
    def load_index(self) -> Optional[Dict[str, Any]]:
        index_path = self.root / "index.json"
        if not index_path.is_file():
            self.err("index.json nao encontrado na raiz do repositorio")
            return None

        def no_duplicate_keys(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
            obj: Dict[str, Any] = {}
            for key, value in pairs:
                if key in obj:
                    raise ValueError(f"chave JSON duplicada: {key!r}")
                obj[key] = value
            return obj

        try:
            raw = index_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            self.err(f"nao foi possivel ler index.json: {exc}")
            return None
        try:
            data = json.loads(raw, object_pairs_hook=no_duplicate_keys)
        except (ValueError, json.JSONDecodeError) as exc:
            self.err(f"index.json nao e um JSON valido: {exc}")
            return None
        if not isinstance(data, dict):
            self.err("index.json deve ser um objeto JSON")
            return None
        return data

    def validate_top_level(self, data: Dict[str, Any]) -> List[Any]:
        schema = data.get("schema")
        if isinstance(schema, bool) or schema != 1:
            self.err("index.json: campo 'schema' deve ser o inteiro 1")
        if not self.is_nonempty_str(data.get("name")):
            self.err("index.json: campo 'name' obrigatorio e nao vazio")
        if not self.is_nonempty_str(data.get("description")):
            self.err("index.json: campo 'description' obrigatorio e nao vazio")
        updated = data.get("updated")
        if not isinstance(updated, str) or not DATE_RE.match(updated):
            self.err("index.json: campo 'updated' obrigatorio no formato YYYY-MM-DD")
        else:
            try:
                parsed = date.fromisoformat(updated)
                if parsed.strftime("%Y-%m-%d") != updated:
                    raise ValueError("data nao canonica")
            except ValueError:
                self.err(f"index.json: 'updated' com data invalida: {updated!r}")

        notes = data.get("notes")
        if notes is not None and not isinstance(notes, str):
            self.err("index.json: campo 'notes' deve ser string quando presente")

        apps = data.get("apps")
        if not isinstance(apps, list) or not apps:
            self.err("index.json: campo 'apps' deve ser uma lista nao vazia")
            return []
        return apps

    # ------------------------------------------------------------------- apps
    def validate_app(self, app: Any, idx: int, seen_ids: Set[str]) -> None:
        if not isinstance(app, dict):
            self.err(f"apps[{idx}]: entrada deve ser um objeto JSON")
            return

        app_id = app.get("id")
        if isinstance(app_id, str) and app_id.strip():
            prefix = f"app {app_id!r}: "
        else:
            prefix = f"apps[{idx}]: "

        # Campos de texto obrigatorios
        for field in REQUIRED_APP_TEXT:
            value = app.get(field)
            if not self.is_nonempty_str(value):
                self.err(f"campo obrigatorio '{field}' ausente ou vazio", prefix)

        # Tipos de campos de texto presentes
        for field in TEXT_FIELDS:
            if field in app and app[field] is not None and not isinstance(app[field], str):
                self.err(f"campo '{field}' deve ser string", prefix)

        for field in REQUIRED_APP_BOOL:
            if field not in app:
                self.err(f"campo booleano obrigatorio '{field}' ausente", prefix)
            elif not isinstance(app[field], bool):
                self.err(f"campo '{field}' deve ser booleano (true/false)", prefix)

        for field in BOOL_FIELDS:
            if field in app and not isinstance(app[field], bool):
                self.err(f"campo '{field}' deve ser booleano (true/false)", prefix)

        # id
        if isinstance(app_id, str):
            if not ID_RE.match(app_id) or app_id in (".", ".."):
                self.err(
                    "id invalido: use apenas [A-Za-z0-9._-], 1 a 63 caracteres, "
                    "sem '.' ou '..'",
                    prefix,
                )
            elif app_id in seen_ids:
                self.err("id duplicado no index.json", prefix)
            else:
                seen_ids.add(app_id)

        # kind
        kind = app.get("kind")
        if isinstance(kind, str) and kind not in ALLOWED_KINDS:
            self.err(
                f"kind invalido {kind!r}; use 'ndk' (com ndk_app_path no manifest) "
                "ou 'app' (app Roku normal)",
                prefix,
            )

        # target
        target = app.get("target")
        if isinstance(target, str) and target.strip():
            if target == "auto":
                pass
            elif SLOT_RE.match(target):
                self.warn(
                    f"target explicito {target!r}: use 'auto' salvo necessidade "
                    "justificada e nunca aponte para slot/app de sistema",
                    prefix,
                )
            else:
                self.err(
                    "target deve ser 'auto' ou um slot numerico seguro (3 a 9 digitos)",
                    prefix,
                )

        # description / experimental
        description = app.get("description")
        if isinstance(description, str) and description.strip():
            if app.get("experimental") is True:
                low = self.norm_text(description)
                if not any(hint in low for hint in EXPERIMENTAL_HINTS):
                    self.warn(
                        "app experimental: a descricao deveria avisar que e "
                        "experimental/PoC/ruim",
                        prefix,
                    )

        # warning / root
        warning = app.get("warning")
        if isinstance(warning, str) and warning.strip():
            if app.get("requires_root") is True and "root" not in warning.lower():
                self.warn(
                    "requires_root=true: o campo 'warning' deveria mencionar "
                    "root/superroot e o risco",
                    prefix,
                )

        # package/url
        package = app.get("package")
        url = app.get("url")
        has_package = self.is_nonempty_str(package)
        has_url = self.is_nonempty_str(url)

        if package is not None and not isinstance(package, str):
            self.err("campo 'package' deve ser string", prefix)
        if url is not None and not isinstance(url, str):
            self.err("campo 'url' deve ser string", prefix)

        if has_package and isinstance(package, str):
            if not PACKAGE_RE.match(package) or "/" in package or "\\" in package:
                self.err(
                    "package deve ser apenas o nome do arquivo .zip em packages/ "
                    "(ex.: meuapp.zip), sem diretorios",
                    prefix,
                )
                has_package = False
                package = None

        if not has_package and not has_url:
            self.err("app precisa de 'package' e/ou 'url'", prefix)
            return

        # URL ausente mas package presente: o manager deriva packages/<package>
        if not has_url and has_package:
            url = f"packages/{package}"
            has_url = True
            self.warn(
                "sem campo 'url'; usando packages/<package> (recomendado declarar url)",
                prefix,
            )

        if not isinstance(url, str) or not url.strip():
            return
        if any(ch.isspace() for ch in url) or any(ord(ch) < 0x20 for ch in url):
            self.err("url contem espacos/caracteres de controle", prefix)
            return

        if SCHEME_RE.match(url) or url.startswith("//"):
            self.validate_external_url(app, prefix, url, package if has_package else None)
        else:
            self.validate_local_url(app, prefix, url, package if has_package else None)

    def validate_external_url(
        self, app: Dict[str, Any], prefix: str, url: str, package: Any
    ) -> None:
        parts = urlsplit(url)
        scheme = parts.scheme.lower()
        if scheme == "http":
            self.err("URL externa deve usar https:// (http e recusado)", prefix)
            return
        if scheme != "https":
            self.err(f"URL externa com esquema nao permitido: {parts.scheme!r}", prefix)
            return
        if not parts.hostname:
            self.err("URL externa https:// sem host valido", prefix)
            return
        if parts.username is not None or parts.password is not None:
            self.err("URL externa nao pode conter credenciais embutidas", prefix)
            return

        self.external_apps.append(str(app.get("id", "?")))
        self.warn(
            "URL externa https://: o conteudo NAO e baixado/validado pelo CI; "
            "confira manualmente disponibilidade, CORS (Access-Control-Allow-Origin: *) "
            "e download direto do ZIP",
            prefix,
        )
        if package is not None:
            self.warn(
                "campo 'package' presente junto de URL externa (ignorado para "
                "download; remova para evitar confusao)",
                prefix,
            )
        size = app.get("size")
        md5 = app.get("md5")
        if size is None or md5 is None:
            self.warn(
                "URL externa sem size/md5: opcional, mas o autor deve publicar "
                "tamanho/hash no proprio repo/release",
                prefix,
            )
        if size is not None and (
            isinstance(size, bool) or not isinstance(size, int) or size <= 0
        ):
            self.err("campo 'size' deve ser inteiro positivo", prefix)
        if md5 is not None:
            if not isinstance(md5, str) or not MD5_RE.match(md5):
                self.err("campo 'md5' deve ter 32 caracteres hexadecimais minusculos", prefix)
            else:
                self.warn(
                    "md5 de URL externa nao e verificavel pelo validador local/CI",
                    prefix,
                )

    def validate_local_url(
        self, app: Dict[str, Any], prefix: str, url: str, package: Any
    ) -> None:
        if url.startswith("/") or url.startswith("\\"):
            self.err("url relativa nao pode ser absoluta (comecar com / ou \\)", prefix)
            return
        if "?" in url or "#" in url:
            self.err("url relativa nao pode conter query (?) ou fragmento (#)", prefix)
            return
        if "\\" in url:
            self.err("url relativa nao pode conter '\\'", prefix)
            return
        rel_tmp = url[2:] if url.startswith("./") else url
        parts = rel_tmp.split("/")
        if any(p == ".." for p in parts):
            self.err("url relativa com path traversal ('..')", prefix)
            return
        if any(p in ("", ".") for p in parts):
            self.err("url relativa com caminho vazio/'.' ou barras duplicadas", prefix)
            return

        root_real = self.root.resolve()
        target = (root_real / rel_tmp).resolve()
        try:
            rel_resolved = target.relative_to(root_real).as_posix()
        except ValueError:
            self.err("url relativa escapa da raiz do repositorio", prefix)
            return

        if not rel_resolved.endswith(".zip"):
            self.err("url local deve apontar para um arquivo .zip", prefix)
            return

        if package is not None and rel_resolved != f"packages/{package}":
            self.err(
                f"url local {rel_resolved!r} nao corresponde a package {package!r}; "
                "use url 'packages/<package>'",
                prefix,
            )

        if not rel_resolved.startswith("packages/"):
            self.warn(
                f"pacote local em {rel_resolved!r} fora de packages/ "
                "(preferencialmente coloque o ZIP em packages/<algo>.zip)",
                prefix,
            )

        if not target.is_file():
            self.err(f"arquivo local nao encontrado: {rel_resolved}", prefix)
            return

        if target.is_symlink():
            self.warn(f"{rel_resolved} e um symlink; prefira arquivo regular", prefix)

        self.local_packages_checked.add(rel_resolved)
        actual_size = target.stat().st_size
        actual_md5 = self.md5_file(target)

        size = app.get("size")
        if size is None:
            self.err("app com pacote local exige campo 'size'", prefix)
        elif isinstance(size, bool) or not isinstance(size, int) or size <= 0:
            self.err("campo 'size' deve ser inteiro positivo (bytes)", prefix)
        elif size != actual_size:
            self.err(
                f"size incorreto: index.json={size}, arquivo real={actual_size}",
                prefix,
            )

        md5 = app.get("md5")
        if md5 is None:
            self.err("app com pacote local exige campo 'md5'", prefix)
        elif not isinstance(md5, str) or not MD5_RE.match(md5):
            self.err("campo 'md5' deve ter 32 caracteres hexadecimais minusculos", prefix)
        elif md5 != actual_md5:
            self.err(
                f"md5 incorreto: index.json={md5}, arquivo real={actual_md5}",
                prefix,
            )

        if actual_size > MAX_ZIP_BYTES:
            self.err(
                f"pacote local com {actual_size} bytes excede o limite de "
                f"{MAX_ZIP_BYTES} bytes (32 MiB) do gerenciador",
                prefix,
            )

        info = self.inspect_zip(target, rel_resolved)
        for msg in info["errors"]:
            self.err(msg, prefix)
        for msg in info["warnings"]:
            self.warn(msg, prefix)
        if info["fatal"] or info["manifest"] is None:
            return

        manifest: Dict[str, str] = info["manifest"]
        files: Set[str] = info["files"]
        kind = app.get("kind")

        # title do manifest
        title = manifest.get("title", "").strip()
        if not title:
            self.err("manifest do pacote sem 'title=' nao vazio", prefix)
        else:
            name = app.get("name")
            if isinstance(name, str) and name.strip():
                if not self.names_coherent(title, name):
                    self.warn(
                        f"name do index.json ({name!r}) difere do title do manifest "
                        f"({title!r})",
                        prefix,
                    )

        ndk_path = manifest.get("ndk_app_path")
        ndk_norm: Optional[str] = None
        if ndk_path is not None:
            ndk_path = ndk_path.strip()
            if not ndk_path or ".." in ndk_path.replace("\\", "/").split("/"):
                self.err("manifest com ndk_app_path vazio ou suspeito", prefix)
                ndk_path = None
            else:
                ndk_norm = ndk_path.lstrip("/")
                if ndk_norm not in files:
                    self.err(
                        f"ndk_app_path={ndk_path!r} nao existe como arquivo dentro do ZIP",
                        prefix,
                    )

        if kind == "ndk":
            raw = manifest.get("ndk_app_path", "").strip()
            if not raw:
                self.err(
                    "kind='ndk' exige 'ndk_app_path=...' no manifest do ZIP",
                    prefix,
                )
        elif kind == "app":
            if "ndk_app_path" in manifest:
                self.err(
                    "manifest define ndk_app_path mas kind='app'; use kind='ndk'",
                    prefix,
                )

        manifest_id = manifest.get("id", "").strip()
        if manifest_id and isinstance(app.get("id"), str) and manifest_id != app["id"]:
            self.warn(
                f"manifest id={manifest_id!r} difere do id do index.json "
                f"({app['id']!r})",
                prefix,
            )

        entry = app.get("entry")
        if isinstance(entry, str) and entry.strip():
            entry_norm = entry.strip().lstrip("/")
            if ".." in entry_norm.replace("\\", "/").split("/"):
                self.err(f"entry suspeito: {entry!r}", prefix)
            elif entry_norm not in files:
                self.err(f"entry {entry!r} nao existe dentro do ZIP", prefix)
            elif ndk_norm and entry_norm != ndk_norm:
                self.warn(
                    f"entry {entry!r} difere de ndk_app_path {ndk_path!r} no manifest",
                    prefix,
                )

    # ------------------------------------------------------------- zip check
    def inspect_zip(self, zip_path: Path, rel_name: str) -> Dict[str, Any]:
        cached = self._zip_cache.get(zip_path)
        if cached is not None:
            out = dict(cached)
            out["errors"] = list(cached["errors"])
            out["warnings"] = list(cached["warnings"])
            out["files"] = set(cached["files"])
            return out

        result: Dict[str, Any] = {
            "fatal": False,
            "errors": [],
            "warnings": [],
            "has_manifest": False,
            "manifest": None,
            "files": set(),
        }
        errors: List[str] = result["errors"]
        warnings: List[str] = result["warnings"]

        try:
            zf = zipfile.ZipFile(zip_path, "r")
        except (zipfile.BadZipFile, OSError) as exc:
            errors.append(f"{rel_name} nao e um ZIP valido: {exc}")
            result["fatal"] = True
            self._zip_cache[zip_path] = result
            out = dict(result)
            out["errors"] = list(errors)
            out["warnings"] = list(warnings)
            out["files"] = set(result["files"])
            return out

        with zf:
            infos = zf.infolist()
            if not infos:
                errors.append(f"{rel_name} e um ZIP vazio")
                result["fatal"] = True
            seen: Set[str] = set()
            total_uncompressed = 0
            manifest_bytes: Optional[bytes] = None
            for info in infos:
                name = info.filename
                if not name or "\x00" in name:
                    errors.append(f"{rel_name}: entrada com nome vazio/NUL")
                    continue
                if "\\" in name:
                    errors.append(f"{rel_name}: entrada com '\\' suspeito: {name!r}")
                if name.startswith("/") or re.match(r"^[A-Za-z]:", name):
                    errors.append(f"{rel_name}: entrada absoluta proibida: {name!r}")
                trimmed = name.rstrip("/")
                parts = trimmed.split("/") if trimmed else []
                if any(p == ".." for p in parts):
                    errors.append(
                        f"{rel_name}: path traversal ('..') proibido: {name!r}"
                    )
                if any(p in ("", ".") for p in parts):
                    errors.append(f"{rel_name}: caminho com segmento vazio/'.': {name!r}")
                if info.flag_bits & 0x1:
                    errors.append(f"{rel_name}: entrada criptografada nao permitida: {name!r}")
                mode = (info.external_attr >> 16) & 0xFFFF
                if stat.S_ISLNK(mode):
                    errors.append(f"{rel_name}: symlink proibido no ZIP: {name!r}")
                if name in seen:
                    errors.append(f"{rel_name}: entrada duplicada no ZIP: {name!r}")
                seen.add(name)
                total_uncompressed += max(0, info.file_size)
                if not info.is_dir():
                    result["files"].add(trimmed)
                if name == "manifest":
                    result["has_manifest"] = True
                    try:
                        manifest_bytes = zf.read(info)
                    except (zipfile.BadZipFile, RuntimeError, OSError) as exc:
                        errors.append(f"{rel_name}: erro ao ler manifest: {exc}")
                elif name.lower() == "manifest" and name != "manifest":
                    errors.append(
                        f"{rel_name}: manifest deve estar na raiz como 'manifest' "
                        f"(minusculo), nao {name!r}"
                    )

            if total_uncompressed > MAX_UNCOMPRESSED_BYTES:
                errors.append(
                    f"{rel_name}: conteudo descompactado grande demais "
                    f"({total_uncompressed} bytes > {MAX_UNCOMPRESSED_BYTES})"
                )
            else:
                try:
                    bad = zf.testzip()
                    if bad is not None:
                        errors.append(f"{rel_name}: CRC invalido na entrada {bad!r}")
                except (zipfile.BadZipFile, RuntimeError, OSError) as exc:
                    errors.append(f"{rel_name}: ZIP corrompido: {exc}")

            if not result["has_manifest"]:
                errors.append(f"{rel_name}: manifest ausente na raiz do ZIP")
            elif manifest_bytes is not None:
                try:
                    text = manifest_bytes.decode("utf-8-sig")
                except UnicodeDecodeError:
                    errors.append(f"{rel_name}: manifest nao e UTF-8 valido")
                    text = ""
                if text:
                    manifest, manifest_errors = self.parse_manifest(text)
                    result["manifest"] = manifest
                    for msg in manifest_errors:
                        errors.append(f"{rel_name}: {msg}")

        self._zip_cache[zip_path] = result
        out = dict(result)
        out["errors"] = list(errors)
        out["warnings"] = list(warnings)
        out["files"] = set(result["files"])
        return out

    def parse_manifest(self, text: str) -> Tuple[Dict[str, str], List[str]]:
        manifest: Dict[str, str] = {}
        errors: List[str] = []
        if "\x00" in text:
            errors.append("manifest contem byte NUL")
            return manifest, errors
        for lineno, raw_line in enumerate(text.splitlines(), 1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                errors.append(f"manifest linha {lineno}: esperado chave=valor")
                continue
            key, value = line.split("=", 1)
            key = key.strip().lower()
            value = value.strip()
            if not key:
                errors.append(f"manifest linha {lineno}: chave vazia")
                continue
            manifest[key] = value
        return manifest, errors

    @staticmethod
    def norm_text(text: str) -> str:
        decomposed = unicodedata.normalize("NFKD", text)
        ascii_text = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
        return re.sub(r"\s+", " ", ascii_text.casefold()).strip()

    def names_coherent(self, title: str, name: str) -> bool:
        t = self.norm_text(title)
        n = self.norm_text(name)
        if not t or not n:
            return True
        return t in n or n in t

    @staticmethod
    def md5_file(path: Path) -> str:
        digest = hashlib.md5()
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def report_orphan_packages(self) -> None:
        pkg_dir = self.root / "packages"
        if not pkg_dir.is_dir():
            return
        for path in sorted(pkg_dir.iterdir()):
            if path.is_file() and path.name.endswith(".zip"):
                rel = f"packages/{path.name}"
                if rel not in self.local_packages_checked:
                    self.warn(
                        f"{rel} existe em packages/ mas nao e referenciado por "
                        "nenhum app do index.json"
                    )

    # -------------------------------------------------------------- PR check
    def git(self, *args: str) -> Tuple[int, str, str]:
        try:
            proc = subprocess.run(
                ["git", "-C", str(self.root), *args],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=False,
            )
            return proc.returncode, proc.stdout, proc.stderr
        except OSError as exc:
            return 127, "", str(exc)

    def check_pr(self, base_arg: Optional[str], index_data: Dict[str, Any]) -> None:
        base = base_arg or os.environ.get("GITHUB_BASE_REF") or "origin/main"
        candidates = [base]
        if not base.startswith("origin/") and "/" not in base:
            candidates.append(f"origin/{base}")
        resolved: Optional[str] = None
        for cand in candidates:
            code, _, _ = self.git("rev-parse", "--verify", f"{cand}^{{commit}}")
            if code == 0:
                resolved = cand
                break
        if resolved is None:
            self.warn(
                f"--check-pr: ref base {base!r} nao resolvida; pulando validacao de diff "
                "(rode com fetch-depth: 0 ou --base <ref>)"
            )
            return

        code, out, err = self.git("diff", "--name-status", "-M", "-z", f"{resolved}...HEAD")
        if code != 0:
            # fallback sem merge-base (ex.: shallow)
            code, out, err = self.git("diff", "--name-status", "-M", "-z", resolved, "HEAD")
        if code != 0:
            self.warn(f"--check-pr: falha ao obter git diff: {err.strip()}")
            return

        tokens = out.split("\0")
        changes: List[Tuple[str, str, Optional[str]]] = []
        i = 0
        while i < len(tokens):
            status = tokens[i]
            i += 1
            if not status:
                continue
            letter = status.strip()[:1] or "?"
            if letter in ("R", "C"):
                if i + 1 >= len(tokens):
                    break
                old_path = tokens[i]
                new_path = tokens[i + 1]
                i += 2
                changes.append((letter, old_path, new_path))
            else:
                if i >= len(tokens):
                    break
                path = tokens[i]
                i += 1
                changes.append((letter, path, None))

        if not changes:
            self.warn("--check-pr: nenhuma mudanca detectada no diff")
            return

        local_paths: Set[str] = set()
        external_apps: List[str] = []
        apps = index_data.get("apps") if isinstance(index_data, dict) else []
        if isinstance(apps, list):
            for app in apps:
                if not isinstance(app, dict):
                    continue
                url = app.get("url")
                pkg = app.get("package")
                effective_url = (
                    url
                    if isinstance(url, str) and url
                    else (f"packages/{pkg}" if isinstance(pkg, str) and pkg else "")
                )
                if effective_url.startswith("https://") or SCHEME_RE.match(effective_url):
                    if isinstance(app.get("id"), str):
                        external_apps.append(app["id"])
                elif effective_url:
                    rel = (
                        effective_url[2:]
                        if effective_url.startswith("./")
                        else effective_url
                    )
                    local_paths.add(rel)

        changed_paths: Set[str] = set()
        package_changes: List[Tuple[str, str]] = []
        for status, path, new_path in changes:
            changed_paths.add(path)
            if new_path:
                changed_paths.add(new_path)
            target = new_path or path
            if target.startswith("packages/"):
                if target.endswith(".zip") and "/" not in target[len("packages/") :]:
                    package_changes.append((status, target))
                else:
                    self.err(
                        f"arquivo em packages/ deve ser ZIP em packages/<nome>.zip: {target}"
                    )

            # Escopo
            if not self.in_scope(target):
                self.warn(
                    "arquivo fora do escopo tipico de contribuicao de app "
                    f"(revise com cuidado): {target}"
                )
            if target.startswith(".github/workflows/") or target.startswith("tools/"):
                self.warn(
                    f"mudanca em automacao/ferramenta ({target}); "
                    "sera revisada pelo maintainer"
                )

        # Coerencia packages/ <-> index.json
        for status, path in package_changes:
            if status == "D":
                if path in local_paths:
                    self.err(
                        f"pacote {path} removido mas ainda referenciado no index.json"
                    )
                continue
            if path not in local_paths:
                self.err(
                    f"pacote {path} adicionado/alterado mas nao referenciado por "
                    "nenhum app do index.json (url/package coerente)"
                )

        # Novas URLs externas / novos apps: revisao manual
        if "index.json" in changed_paths and external_apps:
            code, old_raw, _ = self.git("show", f"{resolved}:index.json")
            old_external: Set[str] = set()
            old_ids: Set[str] = set()
            if code == 0:
                try:
                    old_data = json.loads(old_raw)
                    old_apps = old_data.get("apps", []) if isinstance(old_data, dict) else []
                    if isinstance(old_apps, list):
                        for old_app in old_apps:
                            if not isinstance(old_app, dict):
                                continue
                            oid = old_app.get("id")
                            ourl = old_app.get("url")
                            if isinstance(oid, str):
                                old_ids.add(oid)
                                if isinstance(ourl, str) and (
                                    ourl.startswith("https://")
                                    or ourl.startswith("http://")
                                ):
                                    old_external.add(oid)
                except ValueError:
                    pass
            for app in apps if isinstance(apps, list) else []:
                if not isinstance(app, dict):
                    continue
                aid = app.get("id")
                aurl = app.get("url")
                if isinstance(aid, str):
                    if aid not in old_ids:
                        self.warn(
                            f"novo app {aid!r} no index.json; revisao manual obrigatoria"
                        )
                    if (
                        isinstance(aurl, str)
                        and (aurl.startswith("https://") or aurl.startswith("http://"))
                        and aid not in old_external
                    ):
                        self.warn(
                            f"app {aid!r} usa URL externa nova; o CI nao valida "
                            "disponibilidade/CORS/conteudo dessa URL"
                        )

    @staticmethod
    def in_scope(path: str) -> bool:
        if path in ("index.json", "README.md", "CONTRIBUTING.md"):
            return True
        if path.startswith("docs/") or path.startswith(".github/"):
            return True
        if path.startswith("tools/"):
            return True
        if path.startswith("packages/") and "/" not in path[len("packages/") :]:
            return path.endswith(".zip")
        return False

    # ----------------------------------------------------------------- report
    def report(self) -> int:
        for msg in self.warnings:
            print(f"AVISO: {msg}")
        for msg in self.errors:
            print(f"ERRO: {msg}")
        if self.errors:
            print(
                f"\nFALHOU: {len(self.errors)} erro(s), {len(self.warnings)} aviso(s)."
            )
            return 1
        print(
            f"OK: {self.apps_checked} app(s) validado(s), "
            f"{len(self.local_packages_checked)} pacote(s) local(is), "
            f"{len(self.external_apps)} URL(s) externa(s) (nao baixadas), "
            f"{len(self.warnings)} aviso(s)."
        )
        return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Valida index.json e packages/ do Miragem Apps."
    )
    parser.add_argument(
        "--root",
        default=None,
        help="raiz do repositorio (padrao: diretorio pai de tools/)",
    )
    parser.add_argument(
        "--check-pr",
        action="store_true",
        help="tambem valida coerencia do diff com a branch base (git)",
    )
    parser.add_argument(
        "--base",
        default=None,
        help="ref base para --check-pr (padrao: GITHUB_BASE_REF ou origin/main)",
    )
    args = parser.parse_args(argv)

    root = (
        Path(args.root).resolve()
        if args.root
        else Path(__file__).resolve().parent.parent
    )
    if not root.is_dir():
        print(f"ERRO: raiz do repositorio nao encontrada: {root}")
        return 1

    validator = Validator(root)
    data = validator.load_index()
    if data is not None:
        apps = validator.validate_top_level(data)
        seen_ids: Set[str] = set()
        for idx, app in enumerate(apps):
            validator.validate_app(app, idx, seen_ids)
            validator.apps_checked += 1
        validator.report_orphan_packages()
        if args.check_pr:
            validator.check_pr(args.base, data)
    return validator.report()


if __name__ == "__main__":
    sys.exit(main())
