"""Editorial contract, schema_version 1 (docs/CONTRACT.md).

The editorial JSON is the only thing an AI writer produces. Everything after it is deterministic
code. Validation fails loudly instead of guessing: a contract error stops the build.
"""
import json
import re
from urllib.parse import urlparse

from .text import find_all, norm_words

from .motion import STYLES

SCENE_TYPES = {"title", "bullets", "metric", "timeline", "end"}
LIMITS = {"title": 60, "headline": 90, "label": 40, "detail": 70, "edition_title": 80}


class ContractError(ValueError):
    def __init__(self, problems):
        self.problems = problems
        super().__init__("\n".join(problems))


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def narration_text(edition):
    return " ".join(seg["text"].strip() for seg in edition["segments"])


def _https(url):
    u = urlparse(url or "")
    return u.scheme == "https" and bool(u.netloc)


def validate(edition):
    """Return the edition unchanged, or raise ContractError listing every problem found."""
    p = []

    def need(obj, key, where, kind=str):
        if not isinstance(obj, dict) or key not in obj or not isinstance(obj[key], kind) or obj[key] in ("", []):
            p.append(f"{where}: '{key}' is required ({kind.__name__})")
            return False
        return True

    def short(value, limit_key, where):
        if isinstance(value, str) and len(value) > LIMITS[limit_key]:
            p.append(f"{where}: longer than {LIMITS[limit_key]} characters ({len(value)})")

    if edition.get("schema_version") != 1:
        p.append("schema_version must be 1")
    for key in ("edition", "title", "language"):
        need(edition, key, "edition")
    if isinstance(edition.get("edition"), str) and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", edition["edition"]):
        p.append("Use a simple edition ID starting with a letter or digit")
    short(edition.get("title"), "edition_title", "edition.title")

    stories = {}
    if need(edition, "stories", "edition", list):
        for i, s in enumerate(edition["stories"]):
            w = f"stories[{i}]"
            if need(s, "id", w) and s["id"] in stories:
                p.append(f"{w}: duplicate id '{s['id']}'")
            need(s, "headline", w)
            short(s.get("headline"), "headline", f"{w}.headline")
            if need(s, "sources", w, list):
                for j, src in enumerate(s["sources"]):
                    need(src, "name", f"{w}.sources[{j}]")
                    if not _https(src.get("url") if isinstance(src, dict) else None):
                        p.append(f"{w}.sources[{j}]: url must be https")
            stories[s.get("id")] = s

    if need(edition, "segments", "edition", list):
        for i, seg in enumerate(edition["segments"]):
            need(seg, "text", f"segments[{i}]")
            if seg.get("story") is not None and seg.get("story") not in stories:
                p.append(f"segments[{i}]: unknown story '{seg.get('story')}'")
    segments_ok = isinstance(edition.get("segments"), list) and all(
        isinstance(s, dict) and isinstance(s.get("text"), str) for s in edition["segments"])
    stories_ok = all(isinstance(s, dict) and isinstance(s.get("sources"), list) for s in stories.values())
    if not segments_ok or not stories_ok:
        raise ContractError(p)  # the checks below need readable segments and stories

    spoken = norm_words(narration_text(edition))

    def anchor(a, where):
        if not isinstance(a, str) or not a.strip():
            p.append(f"{where}: anchor is required")
            return
        hits = find_all(spoken, norm_words(a))
        if len(hits) != 1:
            p.append(f"{where}: anchor \"{a}\" must occur exactly once in the narration (found {len(hits)})")

    scenes = edition.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        p.append("edition: 'scenes' is required (list)")
        raise ContractError(p)
    for i, sc in enumerate(scenes):
        w = f"scenes[{i}]"
        if sc.get("type") not in SCENE_TYPES:
            p.append(f"{w}: type must be one of {sorted(SCENE_TYPES)}")
            continue
        anchor(sc.get("anchor"), w)
        need(sc, "title", w)
        if "illustration" in sc and (sc["type"] != "title" or sc["illustration"] not in STYLES):
            p.append(f"{w}: use signal, growth or orbit on title scenes only")
        short(sc.get("title"), "title", f"{w}.title")
        if sc["type"] in ("bullets", "timeline", "metric") and sc.get("story") not in stories:
            p.append(f"{w}: a {sc['type']} scene must name a known story (got {sc.get('story')!r})")
        if sc.get("story") in stories:
            n = len(stories[sc["story"]]["sources"])
            if not isinstance(sc.get("source"), int) or not 0 <= sc["source"] < n:
                p.append(f"{w}: 'source' must index that story's sources (0..{n - 1})")
        items = sc.get("items", [])
        if sc["type"] in ("bullets", "timeline"):
            if not 1 <= len(items) <= 4:
                p.append(f"{w}: {sc['type']} needs 1 to 4 items")
            for j, it in enumerate(items):
                anchor(it.get("anchor"), f"{w}.items[{j}]")
                need(it, "label", f"{w}.items[{j}]")
                short(it.get("label"), "label", f"{w}.items[{j}].label")
                short(it.get("detail"), "detail", f"{w}.items[{j}].detail")
        if sc["type"] == "metric":
            m = sc.get("metric")
            if need(sc, "metric", w, dict):
                need(m, "value", f"{w}.metric")
                anchor(m.get("anchor"), f"{w}.metric")
                if m.get("qualifier", "exact") not in ("exact", "approx", "over", "under"):
                    p.append(f"{w}.metric: qualifier must be exact, approx, over or under")
    if p:
        raise ContractError(p)
    return edition
