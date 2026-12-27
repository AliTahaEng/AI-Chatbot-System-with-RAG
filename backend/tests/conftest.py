"""The whole application with a real ChromaDB and SQLite. Only Gemini and the embedding model are replaced."""

import re
import zlib
from types import SimpleNamespace

import pytest

from src.main import create_app
from src.services.document_processor import DocumentProcessor
from src.services.rag_service import RAGService


class FakeGemini:
    """Keeps what it was asked and answers with prepared text."""

    def __init__(self):
        self.requests = []
        self.answer = 'An answer'
        self.models = SimpleNamespace(generate_content=self.generate_content)

    def generate_content(self, model, contents):
        self.requests.append(contents)
        if isinstance(self.answer, Exception):
            raise self.answer
        return SimpleNamespace(text=self.answer)


def embed(texts):
    """Counts words into 256 buckets, so texts that share words are near each other."""
    vectors = []
    for text in texts:
        vector = [0.001] * 256
        for word in re.findall(r'\w+', text.lower()):
            vector[zlib.crc32(word.encode()) % 256] += 1
        vectors.append(vector)
    return vectors


@pytest.fixture
def gemini():
    return FakeGemini()


@pytest.fixture
def data_dir(tmp_path):
    return tmp_path / 'data'


@pytest.fixture
def client(gemini, data_dir):
    app = create_app(
        data_dir,
        RAGService(gemini, 'fake', str(data_dir / 'chroma'), embed),
        DocumentProcessor(gemini, 'fake'),
    )
    return app.test_client()
