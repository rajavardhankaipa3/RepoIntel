
from backend.analyzer.scanner import RepositoryScanner
from backend.retrieval.chunker import CodeChunker
from backend.retrieval.retriever import CodeRetriever


repository = "sample_repos/demo_project"

scanner = RepositoryScanner(repository)
files = scanner.scan()

chunker = CodeChunker(repository)
chunks = chunker.chunk_repository(files)

retriever = CodeRetriever()
retriever.index(chunks)

print("=" * 50)
print("REPOINTEL CODE RETRIEVAL")
print("=" * 50)

print("Python files:", len(files))
print("Indexed chunks:", len(chunks))

while True:

    query = input("\nAsk about code: ").strip()

    if query.lower() == "exit":
        break

    results = retriever.search(
        query,
        top_k=3
    )

    if not results:
        print("No relevant code found.")
        continue

    for index, result in enumerate(results, 1):

        print("\n" + "-" * 40)

        print("Result:", index)
        print("File:", result["file"])
        print("Name:", result["name"])
        print("Score:", result["score"])

        print(
            "Lines:",
            result["start_line"],
            "-",
            result["end_line"]
        )

        print("\nCode:")
        print(result["content"])
