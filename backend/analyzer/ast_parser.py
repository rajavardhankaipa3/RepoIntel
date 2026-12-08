
import ast
import tokenize
from pathlib import Path


class ASTParser:

    def parse(self, file_path: Path) -> dict:

        file_path = Path(file_path)

        result = {
            "file": str(file_path),
            "functions": [],
            "classes": [],
            "imports": [],
            "errors": []
        }

        try:
            with tokenize.open(file_path) as file:
                source_code = file.read()

            tree = ast.parse(source_code)

        except (SyntaxError, OSError, UnicodeError) as error:
            result["errors"].append(str(error))
            return result

        for node in ast.walk(tree):

            # Extract functions
            if isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef)
            ):
                result["functions"].append({
                    "name": node.name,
                    "line": node.lineno,
                    "end_line": node.end_lineno,
                    "parameters": [
                        arg.arg for arg in (
                            node.args.posonlyargs
                            + node.args.args
                            + node.args.kwonlyargs
                        )
                    ],
                    "is_async": isinstance(
                        node, ast.AsyncFunctionDef
                    )
                })

            # Extract classes
            elif isinstance(node, ast.ClassDef):
                result["classes"].append({
                    "name": node.name,
                    "line": node.lineno,
                    "end_line": node.end_lineno
                })

            # Extract standard imports
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    result["imports"].append({
                        "module": alias.name,
                        "name": None,
                        "alias": alias.asname,
                        "line": node.lineno,
                        "level": 0
                    })

            # Extract from-import statements
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    result["imports"].append({
                        "module": node.module or "",
                        "name": alias.name,
                        "alias": alias.asname,
                        "line": node.lineno,
                        "level": node.level
                    })

        return result
