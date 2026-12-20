#!/usr/bin/env python3
"""Scan HTML visualization files and update assets/visualizations.js for index.html."""

from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "assets" / "visualizations.js"
EXCLUDED_FILES = {"index.html"}
SCAN_DIRS = [ROOT, ROOT / "visualizations"]

TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
H1_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.IGNORECASE | re.DOTALL)
META_RE = re.compile(
    r'<meta\s+[^>]*name=["\']([^"\']+)["\'][^>]*content=["\']([^"\']*)["\'][^>]*>',
    re.IGNORECASE,
)
META_REV_RE = re.compile(
    r'<meta\s+[^>]*content=["\']([^"\']*)["\'][^>]*name=["\']([^"\']+)["\'][^>]*>',
    re.IGNORECASE,
)
SUBTITLE_RE = re.compile(
    r'<p[^>]*class=["\'][^"\']*subtitle[^"\']*["\'][^>]*>(.*?)</p>',
    re.IGNORECASE | re.DOTALL,
)
TAG_STRIP_RE = re.compile(r"<[^>]+>")


def clean_text(raw: str) -> str:
    """Strip HTML tags, unescape entities, and collapse whitespace."""
    no_tags = TAG_STRIP_RE.sub("", raw)
    return " ".join(html.unescape(no_tags).split())


def title_from_filename(path: Path) -> str:
    """Generate a readable title from an HTML filename."""
    stem = path.stem.replace("_", " ").replace("-", " ")
    return " ".join(word.capitalize() for word in stem.split())


def format_category_slug(slug: str) -> str:
    """Convert folder slug like 'arrays-and-hashing' to 'Arrays & Hashing'."""
    parts = [p for p in re.split(r"[-_]+", slug.strip()) if p]
    formatted = ["&" if p.lower() == "and" else p.capitalize() for p in parts]
    return " ".join(formatted) if formatted else "Algorithms"


def infer_category(html_path: Path) -> str:
    """Infer category from subfolder inside visualizations/ or default to Algorithms."""
    viz_root = ROOT / "visualizations"
    try:
        rel_to_viz = html_path.relative_to(viz_root)
    except ValueError:
        return "Algorithms"
    if len(rel_to_viz.parts) >= 2:
        return format_category_slug(rel_to_viz.parts[0])
    return "Algorithms"


def extract_metadata(html_path: Path) -> dict[str, object]:
    """Extract title, description, category, and tags from an HTML file."""
    content = html_path.read_text(encoding="utf-8", errors="replace")

    metas: dict[str, str] = {}
    for name, val in META_RE.findall(content):
        metas[name.strip().lower()] = clean_text(val)
    for val, name in META_REV_RE.findall(content):
        metas.setdefault(name.strip().lower(), clean_text(val))

    title = ""
    if m := TITLE_RE.search(content):
        title = clean_text(m.group(1))
    elif m := H1_RE.search(content):
        title = clean_text(m.group(1))
    if not title:
        title = title_from_filename(html_path)

    description = metas.get("description", "")
    if not description:
        if m := SUBTITLE_RE.search(content):
            description = clean_text(m.group(1))

    category = metas.get("category", "") or infer_category(html_path)

    raw_tags = metas.get("tags", "")
    tags = [t.strip() for t in raw_tags.split(",") if t.strip()] if raw_tags else []

    rel_path = html_path.relative_to(ROOT).as_posix()
    return {
        "file": rel_path,
        "title": title,
        "description": description or "Interactive visualization.",
        "category": category,
        "tags": tags,
        "added": date.today().isoformat(),
    }


def load_existing_manifest() -> dict[str, dict[str, object]]:
    """Load existing entries keyed by relative file path to preserve manual edits."""
    if not MANIFEST_PATH.exists():
        return {}
    text = MANIFEST_PATH.read_text(encoding="utf-8")
    match = re.search(r"window\.VISUALIZATIONS\s*=\s*(\[.*\])\s*;?", text, re.DOTALL)
    if not match:
        return {}
    try:
        items = json.loads(match.group(1))
    except json.JSONDecodeError:
        return {}
    return {item["file"]: item for item in items if isinstance(item, dict) and "file" in item}


def discover_html_files() -> list[Path]:
    """Find visualization HTML files in root and visualizations/ (recursive)."""
    found: dict[str, Path] = {}
    for base in SCAN_DIRS:
        if not base.exists():
            continue
        pattern = "*.html" if base == ROOT else "**/*.html"
        for path in base.glob(pattern):
            if path.is_file() and path.relative_to(ROOT).as_posix() not in EXCLUDED_FILES:
                rel = path.relative_to(ROOT).as_posix()
                found[rel] = path
    return [found[k] for k in sorted(found)]


def main() -> None:
    existing = load_existing_manifest()
    html_files = discover_html_files()

    entries: list[dict[str, object]] = []
    added_count = 0
    for path in html_files:
        extracted = extract_metadata(path)
        rel = str(extracted["file"])
        prev = existing.get(rel)
        if prev:
            entry = {
                "file": rel,
                "title": prev.get("title") or extracted["title"],
                "description": prev.get("description") or extracted["description"],
                "category": prev.get("category") or extracted["category"],
                "tags": prev.get("tags") if isinstance(prev.get("tags"), list) and prev.get("tags") else extracted["tags"],
                "added": prev.get("added") or extracted["added"],
            }
        else:
            entry = extracted
            added_count += 1
        entries.append(entry)

    removed_count = len(set(existing) - {str(e["file"]) for e in entries})

    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(entries, indent=2, ensure_ascii=False)
    output = (
        "// Auto-generated by scripts/sync.py (safe to customize title, description, category, tags).\n"
        "// Loaded directly by index.html so it works both offline (file://) and on GitHub Pages.\n"
        f"window.VISUALIZATIONS = {payload};\n"
    )
    MANIFEST_PATH.write_text(output, encoding="utf-8")

    print(
        f"Synced {len(entries)} visualization(s) -> {MANIFEST_PATH.relative_to(ROOT)} "
        f"(added: {added_count}, removed: {removed_count})."
    )
    for e in entries:
        print(f"  - {e['title']} ({e['file']})")


if __name__ == "__main__":
    main()
