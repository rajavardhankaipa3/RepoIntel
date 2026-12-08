
import pytest

from backend.repository_manager import RepositoryManager


@pytest.fixture
def manager():
    return RepositoryManager()


def test_repository_discovery(manager):

    repositories = manager.list_repositories()

    assert "demo_project" in repositories
    assert "ecommerce_project" in repositories


def test_load_demo_repository(manager):

    result = manager.load_repository("demo_project")

    assert result["total_modules"] == 3
    assert result["total_dependencies"] == 2


def test_load_ecommerce_repository(manager):

    result = manager.load_repository(
        "ecommerce_project"
    )

    assert result["total_modules"] == 8
    assert result["total_dependencies"] == 10


def test_repository_switching(manager):

    manager.load_repository("demo_project")

    assert len(manager.get_tools().graph.nodes) == 3

    manager.load_repository("ecommerce_project")

    assert len(manager.get_tools().graph.nodes) == 8


def test_ecommerce_impact(manager):

    manager.load_repository("ecommerce_project")

    result = manager.get_tools().impact.analyze(
        "database"
    )

    assert set(result["direct_impact"]) == {
        "auth",
        "cart",
        "inventory",
        "orders"
    }

    assert result["indirect_impact"] == ["main"]

    assert result["total_affected"] == 5


def test_invalid_repository(manager):

    with pytest.raises(ValueError):

        manager.load_repository("nonexistent")


def test_path_traversal_prevention(manager):

    with pytest.raises(ValueError):

        manager.load_repository("../../")


def test_reindex_repository(manager):

    manager.load_repository("demo_project")

    result = manager.reindex()

    assert result["total_modules"] == 3
