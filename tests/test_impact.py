
import networkx as nx
import pytest

from backend.analyzer.impact_analyzer import ImpactAnalyzer


@pytest.fixture
def analyzer():

    graph = nx.DiGraph()

    graph.add_edges_from([
        ("main", "auth"),
        ("auth", "database")
    ])

    return ImpactAnalyzer(graph)


def test_direct_impact(analyzer):

    result = analyzer.analyze("database")

    assert result["direct_impact"] == ["auth"]


def test_indirect_impact(analyzer):

    result = analyzer.analyze("database")

    assert result["indirect_impact"] == ["main"]


def test_total_affected(analyzer):

    result = analyzer.analyze("database")

    assert result["total_affected"] == 2


def test_no_impact(analyzer):

    result = analyzer.analyze("main")

    assert result["total_affected"] == 0


def test_invalid_module(analyzer):

    with pytest.raises(ValueError):
        analyzer.analyze("unknown")


def test_circular_dependency():

    graph = nx.DiGraph()

    graph.add_edges_from([
        ("a", "b"),
        ("b", "a")
    ])

    result = ImpactAnalyzer(graph).analyze("a")

    assert result["total_affected"] == 1
    assert result["direct_impact"] == ["b"]
