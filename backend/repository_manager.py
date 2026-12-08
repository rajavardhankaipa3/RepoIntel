
from pathlib import Path
from threading import RLock

from backend.intelligence.tools import RepositoryTools
from backend.intelligence.agent import RepoIntelAgent


class RepositoryManager:

    def __init__(self):

        self.root = (
            Path(__file__).resolve().parents[1]
            / "sample_repos"
        )

        self.active_repository = "demo_project"

        self.tools = None
        self.agent = None

        self.lock = RLock()

    def list_repositories(self):

        return sorted(
            folder.name
            for folder in self.root.iterdir()
            if folder.is_dir()
            and not folder.is_symlink()
            and not folder.name.startswith(".")
            and folder.resolve().parent
            == self.root.resolve()
        )

    def load_repository(self, name):

        with self.lock:

            if name not in self.list_repositories():

                raise ValueError(
                    "Repository not found"
                )

            path = self.root / name

            new_tools = RepositoryTools(str(path))

            self.active_repository = name
            self.tools = new_tools
            self.agent = None

            return {
                "repository": name,
                "total_modules": len(
                    self.tools.graph.nodes
                ),
                "total_dependencies": len(
                    self.tools.graph.edges
                )
            }

    def get_tools(self):

        with self.lock:

            if self.tools is None:

                self.load_repository(
                    self.active_repository
                )

            return self.tools

    def get_agent(self):

        with self.lock:

            if self.agent is None:

                path = (
                    self.root
                    / self.active_repository
                )

                self.agent = RepoIntelAgent(
                    str(path)
                )

                self.agent.tools = self.get_tools()

            return self.agent

    def reindex(self):

        with self.lock:

            return self.load_repository(
                self.active_repository
            )


repository_manager = RepositoryManager()
