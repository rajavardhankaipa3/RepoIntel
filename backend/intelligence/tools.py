
from backend.analyzer.dependency_graph import DependencyGraph
from backend.analyzer.impact_analyzer import ImpactAnalyzer
from backend.retrieval.chunker import CodeChunker
from backend.retrieval.retriever import CodeRetriever


class RepositoryTools:

    def __init__(self, repository_path: str):

        self.builder = DependencyGraph(repository_path)
        self.builder.build()

        self.graph = self.builder.graph
        self.impact = ImpactAnalyzer(self.graph)

        chunker = CodeChunker(repository_path)

        files = list(self.builder.module_map.values())
        chunks = chunker.chunk_repository(files)

        self.retriever = CodeRetriever()
        self.retriever.index(chunks)

        self.trace = []
        self.evidence = []

    def _record(self, tool, arguments, result):

        self.trace.append({
            "tool": tool,
            **arguments
        })

        self.evidence.append({
            "tool": tool,
            "arguments": arguments,
            "result": result
        })

        return result

    def search_code(
        self, query: str, top_k: int = 3
    ) -> dict:
        """Search repository source code using a text query."""

        top_k = max(1, min(top_k, 5))

        results = self.retriever.search(query, top_k)

        for result in results:
            content = result["content"]
            result["truncated"] = len(content) > 4000
            result["content"] = content[:4000]

        return self._record(
            "search_code",
            {"query": query, "top_k": top_k},
            {"results": results}
        )

    def get_dependencies(self, module: str) -> dict:
        """Find dependencies and direct dependents of a Python module."""

        if module not in self.graph:
            result = {"error": "Module not found"}

        else:
            result = {
                "module": module,
                "imports": sorted(
                    self.graph.successors(module)
                ),
                "imported_by": sorted(
                    self.graph.predecessors(module)
                )
            }

        return self._record(
            "get_dependencies",
            {"module": module},
            result
        )

    def analyze_impact(self, module: str) -> dict:
        """Calculate direct and indirect potential impact of changing a module."""

        try:
            result = self.impact.analyze(module)

        except ValueError as error:
            result = {"error": str(error)}

        return self._record(
            "analyze_impact",
            {"module": module},
            result
        )

    def inspect_module(self, module: str) -> dict:
        """Inspect functions, classes, imports and parsing errors."""

        metadata = self.builder.metadata.get(module)

        if metadata is None:
            result = {"error": "Module not found"}

        else:
            result = metadata.copy()
            result["file"] = self.graph.nodes[module]["file"]

        return self._record(
            "inspect_module",
            {"module": module},
            result
        )

    def list_modules(self) -> dict:
        """List all available Python module names."""

        return self._record(
            "list_modules",
            {},
            {"modules": sorted(self.graph.nodes)}
        )
