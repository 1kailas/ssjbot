import re
import os
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Set
import yaml

logger = logging.getLogger(__name__)

# Regex patterns for Obsidian Markdown parsing
WIKILINK_PATTERN = re.compile(r'\[\[([^\]\|]+?)(?:\\?\|([^\]]+))?\]\]')
TAG_PATTERN = re.compile(r'(?:^|\s)#[a-zA-Z0-9_\-\/]+(?:\b|$)')
FRONTMATTER_PATTERN = re.compile(r'^---\s*\n(.*?)\n---\s*\n', re.DOTALL)
HEADING_PATTERN = re.compile(r'^(#{1,6})\s+(.+)$', re.MULTILINE)

class ObsidianNote:
    __slots__ = (
        "rel_path",
        "abs_path",
        "title",
        "content",
        "raw_content",
        "frontmatter",
        "outgoing_links",
        "tags",
        "headings",
        "backlinks",
    )

    def __init__(
        self,
        rel_path: str,
        abs_path: Path,
        title: str,
        content: str,
        raw_content: str,
        frontmatter: Dict[str, Any],
        outgoing_links: List[str],
        tags: List[str],
        headings: List[Dict[str, Any]]
    ):
        self.rel_path = rel_path
        self.abs_path = abs_path
        self.title = title
        self.content = content
        self.raw_content = raw_content
        self.frontmatter = frontmatter
        self.outgoing_links = outgoing_links
        self.tags = tags
        self.headings = headings
        self.backlinks: List[str] = [] # populated after whole vault is parsed

    def to_dict(self) -> Dict[str, Any]:
        return {
            "rel_path": self.rel_path,
            "title": self.title,
            "frontmatter": self.frontmatter,
            "outgoing_links": self.outgoing_links,
            "backlinks": self.backlinks,
            "tags": self.tags,
            "headings": self.headings,
            "content_preview": self.content[:300] + ("..." if len(self.content) > 300 else "")
        }

class ObsidianVaultLoader:
    def __init__(self, vault_path: Path):
        self.vault_path = Path(vault_path)
        self.notes: Dict[str, ObsidianNote] = {} # Key is normalized note name / rel path
        self.name_to_relpath: Dict[str, str] = {} # Lookup table for [[WikiLink]] targets

    def scan_and_load(self) -> Dict[str, ObsidianNote]:
        """Scans the entire vault folder, loads all .md files, and resolves backlinks."""
        self.notes.clear()
        self.name_to_relpath.clear()

        if not self.vault_path.exists():
            self.vault_path.mkdir(parents=True, exist_ok=True)
            return self.notes

        md_files = list(self.vault_path.rglob("*.md"))
        
        # Pass 1: Parse notes and register titles/names
        for md_file in md_files:
            rel_path = md_file.relative_to(self.vault_path).as_posix()
            try:
                raw_text = md_file.read_text(encoding="utf-8")
            except Exception as e:
                logger.error(f"Error reading {md_file}: {e}")
                continue

            note = self._parse_markdown(rel_path, md_file, raw_text)
            self.notes[rel_path] = note
            
            # Map bare filename (without .md) to rel_path
            stem = md_file.stem
            self.name_to_relpath[stem.lower()] = rel_path
            self.name_to_relpath[rel_path.lower()] = rel_path
            if rel_path.endswith(".md"):
                self.name_to_relpath[rel_path[:-3].lower()] = rel_path

            # Also map any aliases in frontmatter
            aliases = note.frontmatter.get("aliases", [])
            if isinstance(aliases, str):
                aliases = [aliases]
            for alias in aliases:
                self.name_to_relpath[alias.lower()] = rel_path

        # Pass 2: Resolve backlinks
        for rel_path, note in self.notes.items():
            for target_link in note.outgoing_links:
                target_norm = target_link.split("#")[0].strip().lower()
                target_rel = self.name_to_relpath.get(target_norm)
                if target_rel and target_rel in self.notes:
                    if rel_path not in self.notes[target_rel].backlinks:
                        self.notes[target_rel].backlinks.append(rel_path)

        return self.notes

    def _parse_markdown(self, rel_path: str, abs_path: Path, raw_text: str) -> ObsidianNote:
        frontmatter: Dict[str, Any] = {}
        content = raw_text

        # Extract YAML frontmatter
        fm_match = FRONTMATTER_PATTERN.match(raw_text)
        if fm_match:
            try:
                fm_data = yaml.safe_load(fm_match.group(1))
                if isinstance(fm_data, dict):
                    frontmatter = fm_data
                content = raw_text[fm_match.end():]
            except Exception:
                pass

        # Note Title resolution: frontmatter title > first # Heading > file stem
        title = frontmatter.get("title")
        if not title:
            h1_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            if h1_match:
                title = h1_match.group(1).strip()
            else:
                title = abs_path.stem.replace("_", " ")

        # Extract [[wikilinks]]
        outgoing_links: List[str] = []
        for match in WIKILINK_PATTERN.finditer(content):
            target = match.group(1).rstrip('\\').strip()
            if target and target not in outgoing_links:
                outgoing_links.append(target)

        # Extract tags (#tag and frontmatter tags)
        tags_set: Set[str] = set()
        fm_tags = frontmatter.get("tags", [])
        if isinstance(fm_tags, str):
            tags_set.update([t.strip().lstrip("#") for t in fm_tags.split(",")])
        elif isinstance(fm_tags, list):
            tags_set.update([str(t).strip().lstrip("#") for t in fm_tags])

        for match in TAG_PATTERN.finditer(content):
            tag_str = match.group(0).strip().lstrip("#")
            if tag_str:
                tags_set.add(tag_str)

        # Extract headings structure
        headings: List[Dict[str, Any]] = []
        for match in HEADING_PATTERN.finditer(content):
            level = len(match.group(1))
            heading_text = match.group(2).strip()
            headings.append({"level": level, "text": heading_text})

        return ObsidianNote(
            rel_path=rel_path,
            abs_path=abs_path,
            title=title,
            content=content.strip(),
            raw_content=raw_text,
            frontmatter=frontmatter,
            outgoing_links=outgoing_links,
            tags=sorted(list(tags_set)),
            headings=headings
        )
