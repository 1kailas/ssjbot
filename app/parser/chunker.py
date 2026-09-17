import re
from typing import List, Dict, Any
from pathlib import Path
from .obsidian_loader import ObsidianNote

class DocumentChunk:
    __slots__ = (
        "chunk_id",
        "note_rel_path",
        "note_title",
        "section_title",
        "heading_path",
        "content",
        "full_context_text",
        "tags",
        "outgoing_links",
        "metadata",
    )

    def __init__(
        self,
        chunk_id: str,
        note_rel_path: str,
        note_title: str,
        section_title: str,
        heading_path: str,
        content: str,
        full_context_text: str,
        tags: List[str],
        outgoing_links: List[str],
        metadata: Dict[str, Any]
    ):
        self.chunk_id = chunk_id
        self.note_rel_path = note_rel_path
        self.note_title = note_title
        self.section_title = section_title
        self.heading_path = heading_path
        self.content = content
        self.full_context_text = full_context_text
        self.tags = tags
        self.outgoing_links = outgoing_links
        self.metadata = metadata

    def to_dict(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "note_rel_path": self.note_rel_path,
            "note_title": self.note_title,
            "section_title": self.section_title,
            "heading_path": self.heading_path,
            "content": self.content,
            "full_context_text": self.full_context_text,
            "tags": self.tags,
            "outgoing_links": self.outgoing_links,
            "metadata": self.metadata
        }

class MarkdownChunker:
    def __init__(self, max_chunk_size: int = 500, min_chunk_size: int = 50):
        self.max_chunk_size = max_chunk_size
        self.min_chunk_size = min_chunk_size

    def chunk_notes(self, notes: Dict[str, ObsidianNote]) -> List[DocumentChunk]:
        all_chunks: List[DocumentChunk] = []

        for rel_path, note in notes.items():
            chunks = self._chunk_single_note(note)
            all_chunks.extend(chunks)

        return all_chunks

    def _chunk_single_note(self, note: ObsidianNote) -> List[DocumentChunk]:
        chunks: List[DocumentChunk] = []
        content = note.content.strip()

        if not content:
            return chunks

        # Split content by markdown headings (H1, H2, H3, H4)
        heading_split_pattern = re.compile(r'(?=^(?:#{1,4})\s+)', re.MULTILINE)
        sections = heading_split_pattern.split(content)

        category = Path(note.rel_path).parent.as_posix()
        if category == ".":
            category = "General"

        chunk_idx = 0
        current_heading_path = [note.title]

        for sec in sections:
            sec = sec.strip()
            if not sec:
                continue

            # Determine heading of this section if any
            first_line = sec.split("\n")[0]
            h_match = re.match(r'^(#{1,4})\s+(.+)$', first_line)
            
            section_title = note.title
            if h_match:
                level = len(h_match.group(1))
                h_text = h_match.group(2).strip()
                section_title = h_text
                # update breadcrumb hierarchy
                if level == 1:
                    current_heading_path = [h_text]
                elif level == 2:
                    current_heading_path = [current_heading_path[0], h_text] if current_heading_path else [h_text]
                else:
                    current_heading_path = current_heading_path[:level-1] + [h_text]

            breadcrumb_str = " > ".join(current_heading_path)

            # Build enriched context text for embedding & retrieval
            tags_str = ", ".join(note.tags) if note.tags else "None"
            links_in_sec = re.findall(r'\[\[([^\]\|]+)(?:\|([^\]]+))?\]\]', sec)
            sec_links = [l[0].strip() for l in links_in_sec]

            full_context_text = (
                f"Document: {note.title} (Category: {category})\n"
                f"Section: {breadcrumb_str}\n"
                f"Tags: {tags_str}\n\n"
                f"{sec}"
            )

            chunk_id = f"{note.rel_path}#chunk_{chunk_idx}"
            chunks.append(DocumentChunk(
                chunk_id=chunk_id,
                note_rel_path=note.rel_path,
                note_title=note.title,
                section_title=section_title,
                heading_path=breadcrumb_str,
                content=sec,
                full_context_text=full_context_text,
                tags=note.tags,
                outgoing_links=sec_links,
                metadata={
                    "category": category,
                    "frontmatter": note.frontmatter,
                    "headings": [h["text"] for h in note.headings]
                }
            ))
            chunk_idx += 1

        return chunks
