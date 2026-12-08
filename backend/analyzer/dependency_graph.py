
from pathlib import Path

import networkx as nx

from backend.analyzer.scanner import RepositoryScanner
from backend.analyzer.ast_parser import ASTParser


class DependencyGraph:

    def __init__(self, repository_path: str):
        self.repository_path = Path(repository_path).resolve()
        self.graph = nx.DiGraph()
        self.module_map = {}
        self.metadata = {}

    def get_module_name(self, file_path: Path) -> str:

        relative_path = file_path.relative_to(
            self.repository_path
        )

        parts = list(relative_path.with_suffix("").parts)

        if parts[-1] == "__init__":
            parts.pop()

        return ".".join(parts)

    def resolve_import(self, current_module, import_data):

        module = import_data["module"]
        name = import_data["name"]
        level = import_data["level"]

        if level > 0:

            current_file = self.module_map[current_module]

            if current_file.name == "__init__.py":
                package = current_module.split(".")
            else:
                package = current_module.split(".")[:-1]

            if level > len(package):
                return None

            if level > 1:
                package = package[:-(level - 1)]

            module = ".".join(
                package + ([module] if module else [])
            )

        candidates = []

        if module and name:
            candidates.append(f"{module}.{name}")

        if module:
            candidates.append(module)

        for candidate in candidates:
            if candidate in self.module_map:
                return candidate

        return None

    def build(self) -> nx.DiGraph:

        self.graph.clear()
        self.module_map.clear()
        self.metadata.clear()

        scanner = RepositoryScanner(
            str(self.repository_path)
        )

        parser = ASTParser()
        files = scanner.scan()

        # Register every local module first
        for file in files:

            module_name = self.get_module_name(file)

            self.module_map[module_name] = file

            self.graph.add_node(
                module_name,
                file=str(
                    file.relative_to(self.repository_path)
                )
            )

        # Analyse imports and create relationships
        for module_name, file in self.module_map.items():

            result = parser.parse(file)
            self.metadata[module_name] = result

            for import_data in result["imports"]:

                dependency = self.resolve_import(
                    module_name,
                    import_data
                )

                if dependency and dependency != module_name:

                    if not self.graph.has_edge(
                        module_name, dependency
                    ):
                        self.graph.add_edge(
                            module_name,
                            dependency,
                            evidence=[]
                        )

                    self.graph[module_name][dependency][
                        "evidence"
                    ].append(import_data)

        return self.graph
