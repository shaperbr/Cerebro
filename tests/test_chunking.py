import pytest

from app.services.chunking import CHUNK_SIZE, split_pages

PARAGRAPHS = "\n\n".join(f"Parágrafo {n}: " + "texto de exemplo " * 20 for n in range(12))


@pytest.mark.parametrize("page", [PARAGRAPHS, "x" * 3500, "palavra\n" * 600, "  curto  "])
def test_chunks_point_to_the_exact_original_text(page: str) -> None:
    chunks = split_pages([page])

    assert all(page[c.start : c.end] == c.text for c in chunks)
    assert all(0 < len(c.text) <= CHUNK_SIZE for c in chunks)


@pytest.mark.parametrize("page", [PARAGRAPHS, "x" * 3500, "palavra\n" * 600])
def test_chunks_cover_the_whole_page(page: str) -> None:
    covered = {i for c in split_pages([page]) for i in range(c.start, c.end)}

    assert all(i in covered for i, char in enumerate(page) if not char.isspace())


def test_blank_pages_are_skipped_and_numbering_is_kept() -> None:
    assert [c.page for c in split_pages(["um", "  \n", "três"])] == [1, 3]
