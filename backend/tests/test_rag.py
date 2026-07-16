from app.rag.chunker import MarkdownChunker
from app.rag.document_loader import DocumentLoader


def test_chunker_basic():
    chunker = MarkdownChunker(max_chunk_size=500)
    content = "# Title\n\nSome content here.\n\n## Section\n\nMore content."
    chunks = chunker.chunk(content, source="test.md")
    assert len(chunks) > 0
    assert all(c.source == "test.md" for c in chunks)
    assert all(c.content for c in chunks)


def test_chunker_preserves_headings():
    chunker = MarkdownChunker(max_chunk_size=500)
    content = "# Intro\n\nIntro text.\n\n## Methods\n\nMethods text."
    chunks = chunker.chunk(content, source="doc.md")
    headings = [c.metadata["heading"] for c in chunks]
    assert "Intro" in headings
    assert "Methods" in headings


def test_chunker_long_section_split():
    chunker = MarkdownChunker(max_chunk_size=50)
    content = "# Big\n\n" + "A" * 100 + "\n\n" + "B" * 100
    chunks = chunker.chunk(content, source="big.md")
    assert len(chunks) > 1


def test_document_loader_file_not_found():
    try:
        DocumentLoader.load_directory("nonexistent_dir_12345")
        assert False, "Should have raised FileNotFoundError"
    except FileNotFoundError:
        pass
