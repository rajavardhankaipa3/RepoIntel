
import json

from backend.analyzer.scanner import RepositoryScanner
from backend.analyzer.ast_parser import ASTParser


scanner = RepositoryScanner(
    "sample_repos/demo_project"
)

parser = ASTParser()

files = scanner.scan()

for file in files:

    result = parser.parse(file)

    print("\n" + "=" * 50)
    print("Analyzing:", file.name)
    print("=" * 50)

    print(json.dumps(result, indent=4))
