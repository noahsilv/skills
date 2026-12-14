#!/usr/bin/env python3
"""Validate this collection's metadata, relative Markdown links and manifest."""
import argparse
import ast
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path
from urllib.parse import unquote

import yaml

ROOT = Path(__file__).resolve().parents[1]
from build_catalog import REGISTRY, build

SKILLS = set(REGISTRY)
IGNORED_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache", "dist"}
ALLOWED_SUFFIXES = {".md", ".py", ".json", ".txt", ".yml", ".yaml", ".csv"}
DOWNLOADS = {f"downloads/{name}.skill": name for name in sorted(SKILLS)}
SOURCE_ONLY = {f"{name}/evals/evals.json" for name in SKILLS}
INSTRUCTIONS = {"evidence-brief": ("examples/limit/record.md", "examples/limit/brief.md"),
                "prompt-optimizer": ("references/runtime.md", "examples/resume.md")}


def distribution(package, files):
    prefix = ROOT / "skills" / package
    expected = {}
    seen = set()
    # Use the same ordering on Windows (case-insensitive Path) and POSIX.
    for source in sorted(files, key=lambda p: p.as_posix()):
        if not source.is_relative_to(prefix):
            continue
        name = source.relative_to(prefix.parent).as_posix()
        if name in SOURCE_ONLY:
            continue
        if (source.is_symlink() or not source.is_file() or source.stat().st_nlink != 1 or
                not source.resolve().is_relative_to(prefix.resolve()) or
                any(p.startswith(".") or "\\" in p or ":" in p for p in source.relative_to(prefix).parts) or
                (source.suffix not in ALLOWED_SUFFIXES and source.name != "LICENSE") or
                name.casefold() in seen or "evals" in source.relative_to(prefix).parts):
            raise ValueError(f"unexpected distribution source: {name}")
        seen.add(name.casefold())
        expected[name] = source
    if f"{package}/SKILL.md" not in expected:
        raise ValueError(f"missing instructions for {package}")
    return expected


def archive_bytes(package, files):
    """Build the same stored ZIP on every supported host, independent of mtime and umask."""
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, source in distribution(package, files).items():
            member = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            raw = source.read_bytes()
            if b"\x00" in raw:
                raise ValueError(f"unexpected binary file: {name}")
            raw.decode("utf-8")
            archive.writestr(member, raw)
    return output.getvalue()


def verify_download(path, package, files):
    expected = distribution(package, files)
    if path.is_symlink() or not path.is_file():
        raise ValueError("archive must be a regular file")
    with zipfile.ZipFile(path) as archive:
        members = archive.infolist()
        if archive.comment or len(members) != len(expected) or set(archive.namelist()) != set(expected):
            raise ValueError("archive differs from the package's declared distribution files")
        for member in members:
            source = expected[member.filename]
            if member.comment or member.extra or member.file_size != source.stat().st_size:
                raise ValueError(f"archive member metadata differs: {member.filename}")
            if archive.read(member) != source.read_bytes():
                raise ValueError(f"archive member differs from source: {member.filename}")
    if path.read_bytes() != archive_bytes(package, files):
        raise ValueError("archive packaging differs from the deterministic build")


def source_files():
    for path in sorted(ROOT.rglob("*")):
        relative = path.relative_to(ROOT)
        if any(part in IGNORED_DIRS for part in relative.parts):
            continue
        if path.is_symlink():
            raise ValueError(f"symlink not allowed: {relative}")
        if path.is_file():
            yield path


def validate(check_manifest=False):
    errors = []
    try:
        if (ROOT / "catalog" / "skills.json").read_text(encoding="utf-8") != build():
            errors.append("catalog is stale; run scripts/build_catalog.py")
    except (OSError, ValueError, yaml.YAMLError) as exc:
        errors.append(f"catalog invalid: {exc}")
    names = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir() and p.name not in IGNORED_DIRS}
    if names != SKILLS:
        errors.append(f"unexpected skill membership: {sorted(names ^ SKILLS)}")
    index = ROOT / "skills/README.md"
    linked = set(re.findall(r"\]\(([a-z0-9-]+)/README\.md\)", index.read_text(encoding="utf-8"))) if index.is_file() else set()
    if linked != SKILLS:
        errors.append(f"skill README index differs from the catalog: {sorted(linked ^ SKILLS)}")
    for name in sorted(SKILLS):
        path = ROOT / "skills" / name / "SKILL.md"
        if not path.is_file():
            errors.append(f"missing skill: {name}")
            continue
        for required in ("README.md", "LICENSE", *INSTRUCTIONS.get(name, ())):
            if not (path.parent / required).is_file():
                errors.append(f"missing package resource: {name}/{required}")
        if (path.parent / "scripts").is_dir() == (name in INSTRUCTIONS):
            errors.append(f"unexpected package type: {name}")
        content = path.read_text(encoding="utf-8")
        match = re.match(r"\A---\n(.*?)\n---(?:\n|$)", content, re.S)
        try:
            meta = yaml.safe_load(match.group(1)) if match else None
            if not isinstance(meta, dict) or meta.get("name") != name:
                raise ValueError("missing or inconsistent name")
            description = meta.get("description")
            if not isinstance(description, str) or not description.strip() or len(description) > 1024:
                raise ValueError("description must contain 1–1024 characters")
            allowed = {"name", "description", "compatibility", "metadata", "license"}
            if set(meta) - allowed:
                raise ValueError("unexpected metadata fields")
        except (ValueError, yaml.YAMLError) as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")
    try:
        files = list(source_files())
    except ValueError as exc:
        return [str(exc)]
    for download in DOWNLOADS:
        if not (ROOT / download).is_file():
            errors.append(f"missing skill download: {download}")
    for path in files:
        rel = path.relative_to(ROOT)
        if rel.as_posix() in DOWNLOADS:
            try:
                verify_download(path, DOWNLOADS[rel.as_posix()], files)
            except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as exc:
                errors.append(f"invalid skill download: {rel}: {exc}")
            continue
        if path.suffix not in ALLOWED_SUFFIXES and path.name != "LICENSE" and rel.as_posix() not in {".gitignore", ".gitattributes"}:
            errors.append(f"unexpected file type: {rel}")
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeError:
            errors.append(f"non-UTF8 file: {rel}")
            continue
        if "\x00" in content:
            errors.append(f"binary content: {rel}")
        if path.suffix == ".py":
            try:
                ast.parse(content, filename=str(rel))
            except SyntaxError as exc:
                errors.append(f"Python syntax: {rel}: {exc}")
        if path.suffix == ".json":
            try:
                json.loads(content)
            except ValueError as exc:
                errors.append(f"JSON syntax: {rel}: {exc}")
        if path.suffix == ".md":
            for target in re.findall(r"(?<!!)\[[^\]]*\]\(([^\s)]+)\)", content):
                if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
                    continue
                target = unquote(target.split("#")[0])
                resolved = (path.parent / target).resolve()
                if rel.parts[0] == "skills" and len(rel.parts) > 2:
                    package_root = ROOT / "skills" / rel.parts[1]
                    if (not resolved.is_relative_to(package_root) or
                            resolved.relative_to(ROOT / "skills").as_posix() in SOURCE_ONLY):
                        errors.append(f"link is unavailable in the standalone package: {rel}: {target}")
                if not resolved.is_relative_to(ROOT) or not resolved.exists():
                    errors.append(f"broken or escaping link: {rel}: {target}")
    if check_manifest:
        try:
            manifest = json.loads((ROOT / "release-manifest.json").read_text(encoding="utf-8"))
            expected = {entry["path"]: (entry["sha256"], entry["bytes"]) for entry in manifest["files"]}
            if len(expected) != len(manifest["files"]):
                raise ValueError("duplicate manifest paths")
            actual = {}
            for path in files:
                name = path.relative_to(ROOT).as_posix()
                if name != "release-manifest.json":
                    data = path.read_bytes()
                    actual[name] = (hashlib.sha256(data).hexdigest(), len(data))
            if actual != expected:
                missing = sorted(set(expected) - set(actual))
                extra = sorted(set(actual) - set(expected))
                changed = sorted(k for k in actual.keys() & expected.keys() if actual[k] != expected[k])
                errors.append(f"manifest mismatch: missing={missing}, extra={extra}, changed={changed}")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f"invalid manifest: {exc}")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", action="store_true")
    args = parser.parse_args()
    findings = validate(args.manifest)
    for finding in findings:
        print("FAIL:", finding)
    if not findings:
        print(f"PASS: {len(SKILLS)} skill packages; metadata, syntax and local links" + ("; release manifest" if args.manifest else ""))
    raise SystemExit(bool(findings))
