
import json

from backend.analyzer.dependency_graph import DependencyGraph
from backend.analyzer.impact_analyzer import ImpactAnalyzer


builder = DependencyGraph(
    "sample_repos/demo_project"
)

graph = builder.build()

analyzer = ImpactAnalyzer(graph)

module = input("Enter module name: ").strip()

try:
    result = analyzer.analyze(module)
    print(json.dumps(result, indent=4))

except ValueError as error:
    print("Error:", error)
