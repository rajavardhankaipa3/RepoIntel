
from backend.retrieval.chunker import CodeChunker
from backend.retrieval.retriever import CodeRetriever


def test_code_chunking(tmp_path):
    file = tmp_path / "auth.py"
    file.write_text(
        "def login(username):\n"
        "    return username\n"
    )

    chunks = CodeChunker(str(tmp_path)).chunk_file(file)

    assert len(chunks) == 2
    assert chunks[0]["name"] == "login"
    assert chunks[0]["start_line"] == 1


def test_relevant_retrieval():
    retriever = CodeRetriever()

    retriever.index([
        {
            "name": "login",
            "file": "auth.py",
            "content": "def login(username): pass"
        },
        {
            "name": "payment",
            "file": "payment.py",
            "content": "def payment(amount): pass"
        }
    ])

    results = retriever.search("login username")

    assert results[0]["name"] == "login"


def test_empty_index():
    retriever = CodeRetriever()
    retriever.index([])

    assert retriever.search("login") == []


def test_unrelated_query():
    retriever = CodeRetriever()

    retriever.index([
        {
            "name": "login",
            "file": "auth.py",
            "content": "def login(): pass"
        }
    ])

    assert retriever.search("astronomy") == []


def test_top_k():
    retriever = CodeRetriever()

    retriever.index([
        {
            "name": "login",
            "file": "auth.py",
            "content": "login username"
        },
        {
            "name": "login_test",
            "file": "test_auth.py",
            "content": "login test"
        }
    ])

    assert len(retriever.search("login", top_k=1)) == 1
