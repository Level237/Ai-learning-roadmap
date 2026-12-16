import pytest
from app.ingestion import chunk_text


def test_chunk_text_splits_with_overlap():
    # 900 caractères avec chunk_size=400 et overlap=80 :
    # morceau 1 : [0:400], morceau 2 : [320:720], morceau 3 : [640:900] -> 3 morceaux
    text = "a" * 900
    chunks = chunk_text(text, chunk_size=400, overlap=80)
    assert len(chunks) == 3
    assert len(chunks[0]) == 400


def test_chunk_text_empty_returns_empty_list():
    assert chunk_text("   ") == []


def test_chunk_text_invalid_overlap_raises():
    # overlap >= chunk_size provoquerait une boucle infinie -> doit lever ValueError
    with pytest.raises(ValueError):
        chunk_text("texte quelconque", chunk_size=100, overlap=100)