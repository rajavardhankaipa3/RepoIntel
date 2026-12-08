
import pytest

from fastapi.testclient import TestClient

from backend.main import app
from backend.repository_manager import repository_manager
from backend.database import db


@pytest.fixture
def client(tmp_path, monkeypatch):

    # Isolate the test database
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    monkeypatch.setattr(
        db, "DB_PATH", tmp_path / "test_api.db"
    )

    # Reset repository before each test
    repository_manager.load_repository("demo_project")

    with TestClient(app) as test_client:
        yield test_client


# Test 1: Health check

def test_health(client):

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# Test 2: Repository modules

def test_modules(client):

    response = client.get("/api/modules")

    assert response.status_code == 200

    data = response.json()

    assert data["total_modules"] == 3
    assert set(data["modules"]) == {
        "auth", "database", "main"
    }


# Test 3: Dependency graph

def test_graph(client):

    response = client.get("/api/graph")

    assert response.status_code == 200

    data = response.json()

    assert len(data["nodes"]) == 3
    assert len(data["edges"]) == 2


# Test 4: Module inspection

def test_inspect_module(client):

    response = client.get("/api/module/database")

    assert response.status_code == 200

    data = response.json()

    assert data["file"] == "database.py"

    assert any(
        function["name"] == "get_user"
        for function in data["functions"]
    )


# Test 5: Invalid module

def test_invalid_module(client):

    response = client.get("/api/module/nonexistent")

    assert response.status_code == 404


# Test 6: Change impact analysis

def test_impact(client):

    response = client.post(
        "/api/impact",
        json={"module": "database"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["direct_impact"] == ["auth"]
    assert data["indirect_impact"] == ["main"]
    assert data["total_affected"] == 2


# Test 7: Code search

def test_search(client):

    response = client.post(
        "/api/search",
        json={
            "query": "login username",
            "top_k": 3
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_results"] > 0
    assert len(data["results"]) <= 3

    assert any(
        result["file"] == "auth.py"
        for result in data["results"]
    )


# Test 8: Invalid request validation

def test_invalid_request(client):

    response = client.post(
        "/api/impact",
        json={}
    )

    assert response.status_code == 422


# Test 9: AI agent with mocked response

def test_ask_agent(client, monkeypatch):

    class MockAgent:

        def ask(self, question):

            return {
                "question": question,
                "answer": (
                    "Changing database.py potentially "
                    "affects auth.py and main.py."
                ),
                "tools_used": [
                    {
                        "tool": "analyze_impact",
                        "module": "database"
                    }
                ],
                "tool_calls": 1,
                "execution_time": 0.5,
                "evidence": [],
                "synthesis_used": False
            }

    monkeypatch.setattr(
        repository_manager,
        "get_agent",
        lambda: MockAgent()
    )

    response = client.post(
        "/api/ask",
        json={
            "question": (
                "What happens if I modify database.py?"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "auth.py" in data["answer"]
    assert data["tool_calls"] == 1

    # Verify SQLite history integration

    history = client.get("/api/history")

    assert history.status_code == 200
    assert history.json()["total"] == 1

    # Verify statistics integration

    stats = client.get("/api/statistics")

    assert stats.status_code == 200
    assert stats.json()["total_analyses"] == 1
    assert stats.json()["total_tool_calls"] == 1
