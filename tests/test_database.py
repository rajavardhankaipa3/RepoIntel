
import pytest

from backend.database import db

from backend.database.history import (
    save_analysis,
    get_history,
    get_statistics
)


@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):

    monkeypatch.setattr(
        db, "DATA_DIR", tmp_path
    )

    monkeypatch.setattr(
        db, "DB_PATH", tmp_path / "test.db"
    )

    db.initialize_database()


def sample_analysis():

    return {
        "question": "Explain database.py",
        "answer": "Database module explanation",
        "tools_used": [
            {
                "tool": "inspect_module",
                "module": "database"
            }
        ],
        "tool_calls": 1,
        "execution_time": 2.5,
        "synthesis_used": False
    }


def test_empty_history():

    assert get_history() == []


def test_save_analysis():

    analysis_id = save_analysis(sample_analysis())

    assert analysis_id == 1


def test_retrieve_history():

    save_analysis(sample_analysis())

    history = get_history()

    assert len(history) == 1

    assert history[0]["question"] == (
        "Explain database.py"
    )

    assert history[0]["tool_calls"] == 1


def test_statistics():

    save_analysis(sample_analysis())
    save_analysis(sample_analysis())

    stats = get_statistics()

    assert stats["total_analyses"] == 2
    assert stats["total_tool_calls"] == 2
    assert stats["average_response_time"] == 2.5


def test_history_limit():

    for _ in range(5):

        save_analysis(sample_analysis())

    assert len(get_history(limit=2)) == 2
