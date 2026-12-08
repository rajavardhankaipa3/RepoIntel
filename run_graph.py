
from backend.analyzer.dependency_graph import DependencyGraph


builder = DependencyGraph(
    "sample_repos/demo_project"
)

graph = builder.build()

print("DEPENDENCY GRAPH")
print("=" * 40)

print("Total modules:", graph.number_of_nodes())
print("Total dependencies:", graph.number_of_edges())

print("\nModules:")

for node in graph.nodes:
    print(node)

print("\nDependencies:")

for source, target in graph.edges:
    print(f"{source} --> {target}")
