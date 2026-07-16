import re
from dataclasses import dataclass


@dataclass
class Chunk:
    """A single chunk of text extracted from a document.

    Attributes:
        content: The text content of the chunk.
        source: The filename this chunk came from.
        metadata: Additional metadata (heading, position, etc).
    """

    content: str
    source: str
    metadata: dict


class MarkdownChunker:
    """Split Markdown documents into semantic chunks.

    Strategy: split by Markdown headers (##, ###) first.
    If a section is still too long, split further by paragraphs.
    This preserves semantic meaning better than naive character splitting.
    """

    def __init__(self, max_chunk_size: int = 500, overlap: int = 50) -> None:
        self.max_chunk_size = max_chunk_size
        self.overlap = overlap

    def chunk(self, content: str, source: str) -> list[Chunk]:
        sections = self._split_by_headers(content)
        chunks: list[Chunk] = []

        for heading, section_content in sections:
            if len(section_content) <= self.max_chunk_size:
                chunks.append(
                    Chunk(
                        content=section_content.strip(),
                        source=source,
                        metadata={"heading": heading},
                    )
                )
            else:
                sub_chunks = self._split_by_paragraphs(
                    section_content, source, heading
                )
                chunks.extend(sub_chunks)

        return [c for c in chunks if c.content]

    def _split_by_headers(
        self, content: str
    ) -> list[tuple[str, str]]:
        pattern = r"^(#{1,6})\s+(.+)$"
        lines = content.split("\n")
        sections: list[tuple[str, str]] = []
        current_heading = "Introduction"
        current_content: list[str] = []

        for line in lines:
            match = re.match(pattern, line, re.MULTILINE)
            if match:
                if current_content:
                    sections.append(
                        (current_heading, "\n".join(current_content))
                    )
                current_heading = match.group(2).strip()
                current_content = [line]
            else:
                current_content.append(line)

        if current_content:
            sections.append((current_heading, "\n".join(current_content)))

        return sections

    def _split_by_paragraphs(
        self, content: str, source: str, heading: str
    ) -> list[Chunk]:
        paragraphs = content.split("\n\n")
        chunks: list[Chunk] = []
        current_text = ""

        for para in paragraphs:
            if len(current_text) + len(para) <= self.max_chunk_size:
                current_text = f"{current_text}\n\n{para}".strip()
            else:
                if current_text:
                    chunks.append(
                        Chunk(
                            content=current_text,
                            source=source,
                            metadata={"heading": heading},
                        )
                    )
                current_text = para

        if current_text:
            chunks.append(
                Chunk(
                    content=current_text,
                    source=source,
                    metadata={"heading": heading},
                )
            )

        return chunks
