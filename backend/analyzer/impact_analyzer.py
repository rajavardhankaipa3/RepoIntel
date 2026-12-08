
import networkx as nx


class ImpactAnalyzer:

    def __init__(self, graph: nx.DiGraph):
        self.graph = graph

    def analyze(self, module_name: str) -> dict:

        if module_name not in self.graph:
            raise ValueError(
                f"Module '{module_name}' not found"
            )

        # Modules that directly import the target
        direct = set(
            self.graph.predecessors(module_name)
        )

        # All modules that depend on the target
        all_affected = nx.ancestors(
            self.graph, module_name
        )

        indirect = all_affected - direct

        evidence = []

        for module in sorted(all_affected):

            path = nx.shortest_path(
                self.graph,
                source=module,
                target=module_name
            )

            evidence.append({
                "module": module,
                "dependency_path": path,
                "distance": len(path) - 1,
                "import_evidence": [
                    {
                        "source": source,
                        "target": target,
                        "imports": self.graph[source][target].get(
                            "evidence", []
                        )
                    }
                    for source, target in zip(path, path[1:])
                ]
            })

        return {
            "changed_module": module_name,
            "direct_impact": sorted(direct),
            "indirect_impact": sorted(indirect),
            "total_affected": len(all_affected),
            "evidence": evidence
        }
