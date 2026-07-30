"""Splits markdown documents into overlapping chunks along heading/paragraph boundaries."""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Chunk:
    text: str
    source: str
    heading: str
    chunk_id: int


def _split_into_sections(text: str) -> list[tuple[str, str]]:
    """Splits markdown into (heading, body) pairs using '##' headings as boundaries."""
    lines = text.splitlines()
    sections: list[tuple[str, str]] = []
    current_heading = ""
    current_lines: list[str] = []

    for line in lines:
        if re.match(r"^#{1,3}\s+", line):
            if current_lines:
                sections.append((current_heading, "\n".join(current_lines).strip()))
            current_heading = line.lstrip("#").strip()
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_heading, "\n".join(current_lines).strip()))

    return [(h, b) for h, b in sections if b]


def chunk_document(text: str, source: str, max_words: int = 220, overlap_words: int = 40) -> list[Chunk]:
    """Chunks a markdown document by section, further splitting long sections with word overlap."""
    chunks: list[Chunk] = []
    chunk_id = 0

    for heading, body in _split_into_sections(text):
        words = body.split()
        if len(words) <= max_words:
            chunks.append(Chunk(text=f"{heading}\n{body}".strip(), source=source, heading=heading, chunk_id=chunk_id))
            chunk_id += 1
            continue

        start = 0
        while start < len(words):
            end = min(start + max_words, len(words))
            piece = " ".join(words[start:end])
            chunks.append(Chunk(text=f"{heading}\n{piece}".strip(), source=source, heading=heading, chunk_id=chunk_id))
            chunk_id += 1
            if end == len(words):
                break
            start = end - overlap_words

    return chunks
