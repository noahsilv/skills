#!/usr/bin/env python3
"""Suggest skills from an explicit local catalog; never execute their instructions."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys


class ValidationError(ValueError):
    """An input violates the public contract."""


MAX_JSON_BYTES = 2 * 1024 * 1024
SLUG = re.compile(r"[a-z0-9]+(?:[-.][a-z0-9]+)*\Z")
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
ALIAS = re.compile(r"[A-Za-z0-9][A-Za-z0-9 _-]*\Z")
STOPWORDS = frozenset("a an and are as at be by can do for from has have i in is it my of on or our please skill skills that the this to use we with would you".split())


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def exact_keys(value: object, keys: set[str], label: str) -> dict:
    require(type(value) is dict, f"{label} must be an object")
    require(set(value) == keys, f"{label} keys must be exactly {sorted(keys)}")
    return value


def string(value: object, label: str, limit: int = 10000) -> str:
    require(type(value) is str and 0 < len(value) <= limit, f"{label} must be a nonempty string of at most {limit} characters")
    require(value == value.strip() and not any(ord(c) < 32 or ord(c) == 127 or 0xD800 <= ord(c) <= 0xDFFF for c in value), f"{label} has surrounding whitespace, control characters, or invalid Unicode")
    return value


def pairs(items: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in items:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_constant(value: str) -> None:
    raise ValidationError(f"nonfinite JSON number: {value}")


def no_symlinks(path: Path) -> Path:
    absolute = Path(os.path.abspath(path))
    for part in [*reversed(absolute.parents), absolute]:
        require(not part.is_symlink(), f"symlink is not permitted: {part}")
    return absolute


def load_json(path: Path) -> object:
    path = no_symlinks(path)
    require(path.is_file(), f"JSON input is not a regular file: {path}")
    require(path.stat().st_size <= MAX_JSON_BYTES, "JSON input exceeds 2 MiB")
    try:
        with path.open("rb") as stream:
            data = stream.read(MAX_JSON_BYTES + 1)
        require(len(data) <= MAX_JSON_BYTES, "JSON input exceeds 2 MiB")
        return json.loads(data.decode("utf-8"), object_pairs_hook=pairs, parse_constant=reject_constant)
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise ValidationError(f"invalid UTF-8 JSON: {exc}") from exc


def relative_file(root: Path, value: object) -> Path:
    path = string(value, "skill path", 4096)
    parts = path.split("/")
    require(not PurePosixPath(path).is_absolute() and "\\" not in path and ":" not in path, "skill path must be POSIX relative")
    require(all(part not in ("", ".", "..") for part in parts), "skill path contains an empty, dot, or parent component")
    require(parts[-1] == "SKILL.md", "skill path must name SKILL.md")
    target = no_symlinks(root.joinpath(*parts))
    require(target.is_relative_to(root), "skill path escapes supplied root")
    require(target.is_file(), f"skill file is missing or not regular: {path}")
    return target


def tokens(value: str) -> tuple[str, ...]:
    return tuple(re.findall(r"[a-z0-9]+", value.casefold()))


def string_list(value: object, label: str, pattern: re.Pattern, max_items: int = 100) -> list[str]:
    require(type(value) is list and len(value) <= max_items, f"{label} must be a list of at most {max_items} items")
    seen = set()
    for item in value:
        string(item, label, 100)
        require(pattern.fullmatch(item) is not None, f"invalid {label}: {item}")
        require(item not in seen, f"duplicate {label}: {item}")
        seen.add(item)
    return value


def validate_catalog(catalog: object, root: Path) -> list[dict]:
    exact_keys(catalog, {"schema_version", "skills"}, "catalog")
    require(type(catalog["schema_version"]) is int and catalog["schema_version"] == 1, "catalog schema_version must be integer 1")
    entries = catalog["skills"]
    require(type(entries) is list and 1 <= len(entries) <= 1000, "catalog skills must have 1–1000 entries")
    root = no_symlinks(root)
    require(root.is_dir(), "root must be an existing directory")
    identities, paths, physical_files = {}, set(), set()
    validated = []
    for entry in entries:
        exact_keys(entry, {"id", "path", "description", "aliases", "required_capabilities"}, "skill entry")
        ident = string(entry["id"], "skill id", 100)
        require(ID.fullmatch(ident) is not None, "skill id must use lowercase kebab case")
        string(entry["description"], "description")
        aliases = string_list(entry["aliases"], "alias", ALIAS)
        string_list(entry["required_capabilities"], "capability", SLUG)
        for name in [ident, *aliases]:
            normalized = tokens(name)
            require(normalized not in identities, f"duplicate or ambiguous normalized name/alias: {name}")
            identities[normalized] = ident
        target = relative_file(root, entry["path"])
        require(target not in paths, f"duplicate skill path: {entry['path']}")
        info = target.stat()
        physical = (info.st_dev, info.st_ino)
        require(physical not in physical_files, "duplicate skill file via hard link")
        paths.add(target)
        physical_files.add(physical)
        validated.append({**entry, "_target": target})
    return validated


def validate_request(request: object) -> dict:
    require(type(request) is dict, "request must be an object")
    version = request.get("schema_version")
    require(type(version) is int and version in (1, 2, 3), "request schema_version must be integer 1, 2 or 3")
    keys = {"schema_version", "query", "available_capabilities", "limit"}
    if version == 2:
        keys.add("intent")
    if version == 3 and "required_skill_ids" in request:
        keys.add("required_skill_ids")
        string_list(request["required_skill_ids"], "required skill", ID)
    exact_keys(request, keys, "request")
    if version == 3:
        query = request["query"]
        require(type(query) is str and bool(query.strip()) and len(query) <= 10000, "invalid query length")
        require(not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff]", query),
                "query contains unsupported controls or invalid Unicode")
    else:
        string(request["query"], "query")
    require(type(request["limit"]) is int and 1 <= request["limit"] <= 5, "limit must be an integer from 1 to 5")
    string_list(request["available_capabilities"], "capability", SLUG)
    if version == 2:
        intent = exact_keys(request["intent"], {"normalized_query", "excluded_skill_ids", "reviewer", "rationale"}, "intent")
        for key in ("normalized_query", "reviewer", "rationale"):
            string(intent[key], key)
        string_list(intent["excluded_skill_ids"], "excluded skill", ID)
    return request


def phrase_present(query: tuple[str, ...], phrase: tuple[str, ...]) -> bool:
    return any(query[index:index + len(phrase)] == phrase for index in range(len(query) - len(phrase) + 1))


def fingerprint(path: Path) -> str:
    no_symlinks(path)
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode), "skill target must be a regular file")
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        after = os.fstat(stream.fileno())
    require((before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) == (after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns), "skill file changed while hashing")
    return digest


# Version 3 adds a conservative English command layer. Versions 1 and 2
# retain their published token matching and caller-reviewed intent contracts.
MODE = r"(?:persistent|persistant|max)[ -]mode|/(?:max|persistent|persistant)|keep going"
MODEL = r"(?:model [a-z0-9.-]+|gpt[ -]?\d+(?:\.\d+)?(?: [a-z]+)?)"
# Strip model-only prefixes only for a delimited identifier. "Model debt"
# may be the task, and a question about model settings is itself a task.
MODEL_PREFIX = re.compile(
    r"^(?:please\s+)?(?:(?:with|use|in|using)\s+)?"
    r"(?:model [a-z0-9]|gpt[ -]?\d+(?:\.\d+)*(?:-[a-z0-9]+)*)"
    r"(?:(?:[,:;!–—]+|\.(?!\d))\s*|\s+to\s+|$)", re.I)
LEADING = re.compile(
    rf"^(?:please\s+)?(?:(?:with|use|in|using)\s+)?(?:{MODEL}[\s,:()–—-]+(?:in\s+)?)?"
    rf"(?P<mode>{MODE})(?=$|[\s,.;:!()–—-])[\s,.;:!()–—-]*(?:(?:to|for)\s+)?", re.I)
ENDING = re.compile(
    rf"(?:\s+(?:with|in|using)\s+|[\s,;]*(?:—|–|\()\s*|\s+(?=/))(?:{MODEL}\s+)?(?:{MODE})[.)! ]*$", re.I)
QUESTION = re.compile(r"\b(?:which|whether|how|why|can|does|is|what)\b.*"
                      r"\b(?:configuration|settings?|available|enabled|support|compatible|effort|choose|compare)\b", re.I)
NEG = re.compile(r"(?:^|\W)(?:do not|don't|avoid|ignore|not|exclude|excluding|skip|without|never|no|omit|"
                 r"instead of|rather than|except|no need (?:to|for)|neither|not to|leave out|do not want to|don't want to)"
                 r"(?:\s+(?:use|using|run|running|select|invoke|load|choose|apply|include|recommend|launch))?$")
POS = re.compile(r"(?:^|\W)(?:use|using|run|invoke|select|apply|choose|try|load|route to|via|call|start with)$")
KEEP = re.compile(r"(?:^|\W)(?:(?:do not|don't|never)\s+(?:exclude|skip|avoid|ignore|omit)|not only use)$")
JOIN = re.compile(r"[\s'\x60*”\"]*(?:skills?\s*)?(?:,|/|\+|&|and|or|nor|and then|then)"
                  r"(?:\s+(?:and|or|then|also))?(?:\s+(?:the|our|my|a|an))?[\s\x60'\"“*]*", re.I)
ACTIONS = frozenset("prepare draft build plan compare check inspect find reconcile retrieve verify maintain "
                    "improve analyze review recompute insert".split())
ARTICLE = re.compile(r"(?:^|\s)(?:the|our|my|a|an|any|either|both|skill|skills)$")
REFERENCE = re.compile(r"^\s+(?:as (?:an? |the )?(?:source|input|example|reference)|output|file|log|results?)\b", re.I)
IGNORED = STOPWORDS | frozenset("about also am an any at been being both could did does each else get help here if "
    "into make may me need new now only other should so some still than then there these they those us want what "
    "when where which who will without work write your after before tell show give run draft keep using".split())


def remove_modifiers(query):
    text = " ".join(query.split())
    while match := (LEADING.match(text) or MODEL_PREFIX.match(text)):
        rest = text[match.end():]
        if not rest or re.match(r"(?:and|vs|or|versus|settings|configuration|support|limits|reasoning)\b", rest, re.I):
            break
        if match.groupdict().get("mode", "").lower() != "keep going" and QUESTION.match(rest):
            break
        text = rest
    comparing_modes = (len(re.findall(rf"\b(?:{MODE})\b", text, re.I)) >= 2
                       and re.search(r"\b(?:compare|vs|versus|or|difference|between|choose)\b", text, re.I))
    if not comparing_modes and not QUESTION.search(text):
        text = ENDING.sub("", text).strip() or text
    return text


def directives(text, entries):
    """Match full labels, longest first. Only a delimited list inherits the last instruction."""
    by_head = {}
    for entry in entries:
        for name in (entry["id"], *entry["aliases"]):
            key = tokens(name)
            by_head.setdefault(key[0], []).append((key, entry["id"], name))
    for group in by_head.values():
        group.sort(key=lambda item: -len(item[0]))
    # Mask reported commands before parsing. Quoted labels in actual calls
    # remain available. Treat other unmarked prose as a lexical hint only.
    text = text.replace("’", "'").replace("‘", "'")
    text = re.sub(r"""(?i)\b(?:says?|said|reads?|mentions?|example|quoted?|titled)\s*[:,]?\s*"""
                  r"""(?:"[^"]*"|'[^']*'|“[^”]*”|\x60[^\x60]*\x60)""", " ", text)
    lower = text.translate(str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"))
    words = list(re.finditer(r"[a-z0-9]+", lower))
    names = tuple(m[0] for m in words)
    requested, forbidden, mentions, cuts = [], set(), {}, []
    previous = 0
    state = None
    pos = 0
    while pos < len(words):
        start = words[pos].start()
        found = None
        for seq, owner, name in by_head.get(names[pos], ()):
            if names[pos:pos + len(seq)] != seq:
                continue
            stop = words[pos + len(seq) - 1].end()
            if re.fullmatch(r"[a-z0-9 _-]+", lower[start:stop]) and (
                    not start or lower[start-1] not in "-_") and lower[stop:stop+1] not in ("-", "_"):
                found = (owner, name, stop, len(seq))
                break
        if not found:
            pos += 1
            continue
        owner, name, end, length = found
        pos += length
        lead = lower[:start].rstrip(" \x60'\"“$/*:")
        while article := ARTICLE.search(lead):
            lead = lead[:article.start()].rstrip()
        after = lower[end:].lstrip("'\x60\"”*")
        forced = KEEP.search(lead)
        negative = NEG.search(lead)
        called = POS.search(lead)
        cut = start
        if forced:
            state = "request"
        elif negative:
            state = "exclude"
            cut = negative.start()
        elif called or (start and lower[start-1] in "$/"):
            state = None if REFERENCE.match(after) else "request"
        elif (not lead or lead.endswith((".", ";", "!", "?"))) and names[pos-length] in ACTIONS:
            state = "request"
        elif state and JOIN.fullmatch(lower[previous:start]):
            connector = lower[previous:start].strip()
            # "skip X and prepare Y" starts a new action. "skip X or Y"
            # carries the exclusion over a second name or verb phrase.
            if state == "exclude" and connector in {"and", "then", "and then", ", then"} and (
                    names[pos-length] in ACTIONS):
                state = "request"
            else:
                cut = previous
        elif re.match(r"^\s+(?:is\s+)?(?:excluded|off limits|forbidden)\b", after):
            state = "exclude"
        elif names == tokens(name) or (not lead and re.match(r"^\s+(?:skill|workflow)\b", after)):
            state = "request"
        else:
            state = None
        previous = end
        if state == "exclude":
            forbidden.add(owner)
            suffix = re.match(r"['\x60\"”*]*(?:\s+(?:skills?|workflow)\b)?", lower[end:])
            previous = end + (suffix.end() if suffix else 0)
            cuts.append((cut, previous))
        else:
            mentions.setdefault(owner, []).append(name)
            if state == "request" and owner not in requested:
                requested.append(owner)
    for start, end in reversed(cuts):
        text = text[:start] + " " + text[end:]
    return " ".join(text.split()).strip(" ,.;:!?"), requested, forbidden, mentions


def stems(text):
    """Coalesce simple English plurals. Exact labels and output tokens stay unchanged."""
    def singular(s):
        if len(s) > 4 and s.endswith("ies"):
            return s[:-3] + "y"
        if len(s) > 4 and s.endswith("s") and not s.endswith(("ss", "us", "is")):
            return s[:-1]
        return s
    return [singular(w) for w in tokens(text) if w in {"skill", "skills"} or w not in IGNORED]


def rank_v3(entries, request):
    text = remove_modifiers(request["query"])
    lookup, ordered, denied, mentions = directives(text, entries)
    mandatory = request.get("required_skill_ids", [])
    require(set(mandatory) <= {e["id"] for e in entries}, "unknown required skill")
    conflict = sorted((set(ordered) | set(mandatory)) & denied)
    mode_only = bool(LEADING.fullmatch(text) or MODEL_PREFIX.fullmatch(text))
    # Preserve every instruction in original_query. A clause declining to perform
    # an underlying task describes a boundary and should not outrank the requested work.
    lookup = re.sub(r"\bwithout\s+(?:actually\s+)?(?:doing|performing|executing|running|solving)\s+"
                    r"(?:the\s+)?(?:underlying|original|embedded)\b[^.;!?]*", " ", lookup, flags=re.I).strip()
    terms = stems(lookup) if not mode_only else []
    if set(terms) <= {"skill", "workflow"} and not ordered:
        terms = []
    phrases = set(zip(terms, terms[1:]))
    unique = set(terms)
    priority = {owner: i for i, owner in enumerate(ordered)}
    frequencies = Counter()
    fields = []
    for e in entries:
        title = stems(e["id"])
        description = stems(e["description"])
        labels = [title, *[stems(a) for a in e["aliases"]]]
        vocabulary = set(description).union(*labels)
        compound = {pair for words in [description, *labels] for pair in zip(words, words[1:])}
        frequencies.update(vocabulary)
        fields.append((e, set(title), vocabulary, compound))
    candidates = []
    for e, title, vocab, compound in fields:
        owner = e["id"]
        if owner in denied:
            continue
        matched = sorted(unique & vocab)
        exact = sorted(set(mentions.get(owner, [])))
        if mode_only or (not matched and not exact):
            continue
        # Rare vocabulary and adjacent terms break ties between tools with
        # overlapping descriptions. Capability gaps never override an explicit choice.
        weight = sum(1 + int(4 * frequencies[t] <= len(entries)) for t in matched)
        weight += 2 * len(title & unique) + 4 * len(phrases & compound)
        if exact:
            weight += 4
        if "mode" in matched and re.search(r"\b(?:settings?|vs|versus|compare|difference|choose|effort)\b", lookup, re.I):
            weight += 6
        candidates.append((priority.get(owner, len(priority)), -weight, owner, e, exact, matched))
    candidates.sort(key=lambda v: v[:3])
    result = []
    for _, score, owner, entry, labels, matched in candidates[:request["limit"]]:
        missing = sorted(set(entry["required_capabilities"]) - set(request["available_capabilities"]))
        result.append({"id": owner, "path": entry["path"],
                       "match_kind": "requested" if owner in priority else "mentioned" if labels else "lexical",
                       "matched_names": labels, "matched_terms": matched, "lexical_overlap": len(matched),
                       "ranking_points": -score, "skill_sha256": fingerprint(entry["_target"]),
                       "missing_capabilities": missing,
                       "capability_status": "missing_declared" if missing else "declared_available"})
    return {"schema_version": 3, "original_query": request["query"], "lookup": lookup,
            "requested_skill_ids": ordered, "excluded_skill_ids": sorted(denied),
            "required_skill_ids": list(mandatory), "conflicts": conflict,
            "method": "english_commands_then_weighted_terms",
            "status": "conflict" if conflict else "needs_task" if mode_only else "suggestions" if result else "no_match",
            "candidate_count": len(candidates), "omitted_count": len(candidates) - len(result),
            "suggestions": result, "assessment": "Review meaning, constraints and actual capabilities before use. No dispatch or approval."}


def route(catalog: object, request: object, root: Path) -> dict:
    entries = validate_catalog(catalog, root)
    request = validate_request(request)
    if request["schema_version"] == 3:
        return rank_v3(entries, request)
    intent = request.get("intent")
    excluded = set(intent["excluded_skill_ids"]) if intent else set()
    require(excluded <= {entry["id"] for entry in entries}, "excluded skill is not in catalog")
    query = tokens(intent["normalized_query"] if intent else request["query"])
    meaningful = set(query) - STOPWORDS
    candidates = []
    for entry in entries:
        if entry["id"] in excluded:
            continue
        names = [entry["id"], *entry["aliases"]]
        named = sorted(name for name in names if phrase_present(query, tokens(name)))
        vocabulary = set(tokens(" ".join([*names, entry["description"]]))) - STOPWORDS
        matched = sorted(meaningful & vocabulary)
        if not named and not matched:
            continue
        specificity = max((len(tokens(name)) for name in named), default=0)
        candidates.append((bool(named), specificity, len(matched), entry["id"], entry, named, matched))
    candidates.sort(key=lambda item: (-item[0], -item[1], -item[2], item[3]))
    suggestions = []
    for _, _, score, _, entry, named, matched in candidates[:request["limit"]]:
        missing = sorted(set(entry["required_capabilities"]) - set(request["available_capabilities"]))
        suggestions.append({
            "id": entry["id"], "path": entry["path"],
            "match_kind": "named" if named else "lexical",
            "matched_names": named, "matched_terms": matched,
            "lexical_overlap": score,
            "missing_capabilities": missing,
            "capability_status": "missing_declared" if missing else "declared_available",
            "skill_sha256": fingerprint(entry["_target"]),
        })
    result = {
        "schema_version": request["schema_version"], "suggestions": suggestions,
        "candidate_count": len(candidates), "omitted_count": max(0, len(candidates) - request["limit"]),
        "method": "explicit_name_then_token_overlap",
        "assessment": "Deterministic suggestions, not semantic certainty. Capabilities are caller declarations; no tools or skill instructions were executed.",
    }
    if intent:
        result.update(method="reviewed_query_then_token_overlap", intent_assurance="caller_attested",
                      original_query=request["query"], **intent)
    return result


def write_new(path: Path, data: str) -> None:
    target = no_symlinks(path)
    require(target.parent.is_dir(), "output parent directory must already exist")
    # O_EXCL refuses existing files, including a hard link to an input.
    with target.open("x", encoding="utf-8") as stream:
        stream.write(data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", required=True, type=Path)
    parser.add_argument("--root", required=True, type=Path)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--request", type=Path)
    source.add_argument("--query", help="English request using contract 3")
    parser.add_argument("--capability", action="append", default=[])
    parser.add_argument("--require-skill", action="append", default=[])
    parser.add_argument("--limit", type=int, choices=range(1, 6))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.request:
            require(not args.capability and not args.require_skill and args.limit is None,
                    "Use --capability, --require-skill and --limit with --query only")
            request = load_json(args.request)
        else:
            request = {"schema_version": 3, "query": args.query, "limit": args.limit or 3,
                       "available_capabilities": args.capability, "required_skill_ids": args.require_skill}
        result = route(load_json(args.catalog), request, args.root)
        rendered = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        if args.output:
            write_new(args.output, rendered)
        else:
            # JSON on a redirected Windows stream may contain Unicode from the original query.
            print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
        return 0
    except (ValidationError, OSError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
