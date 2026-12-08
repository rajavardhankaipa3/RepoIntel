
import ast
import tokenize
from pathlib import Path


class CodeChunker:

    def __init__(self, repository_path: str):
        self.repository_path = Path(
            repository_path
        ).resolve()

    def chunk_file(self, file_path: Path) -> list[dict]:

        file_path = Path(file_path).resolve()

        try:
            with tokenize.open(file_path) as file:
                source = file.read()

            tree = ast.parse(source)

        except (SyntaxError, OSError, UnicodeError):
            return []

        lines = source.splitlines()
        chunks = []

        relative_path = file_path.relative_to(
            self.repository_path
        ).as_posix()

        for node in ast.walk(tree):

            if isinstance(
                node,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                    ast.ClassDef
                )
            ):

                start = node.lineno
                end = node.end_lineno

                code = "\n".join(
                    lines[start - 1:end]
                )

                chunk_type = (
                    "class"
                    if isinstance(node, ast.ClassDef)
                    else "function"
                )

                chunks.append({
                    "id": f"{relative_path}:{start}",
                    "file": relative_path,
                    "name": node.name,
                    "type": chunk_type,
                    "start_line": start,
                    "end_line": end,
                    "content": code
                })

        # Preserve module-level code
        if source.strip():

            chunks.append({
                "id": f"{relative_path}:module",
                "file": relative_path,
                "name": file_path.stem,
                "type": "module",
                "start_line": 1,
                "end_line": len(lines),
                "content": source
            })

        return chunks

    def chunk_repository(
        self, files: list[Path]
    ) -> list[dict]:

        all_chunks = []

        for file in files:
            all_chunks.extend(
                self.chunk_file(file)
            )

        return all_chunks
