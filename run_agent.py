
import json

from backend.intelligence.agent import RepoIntelAgent


agent = RepoIntelAgent(
    "sample_repos/demo_project"
)

print("=" * 55)
print("REPOINTEL - AI REPOSITORY INTELLIGENCE")
print("=" * 55)

while True:

    question = input("\nAsk RepoIntel: ").strip()

    if question.lower() == "exit":
        break

    if not question:
        continue

    try:

        result = agent.ask(question)

        print("\nAI ANSWER")
        print("-" * 50)
        print(result["answer"])

        print("\nAGENT EXECUTION TRACE")

        print(json.dumps(
            result["tools_used"],
            indent=4
        ))

        print("\nTool calls:", result["tool_calls"])

        print(
            "Execution time:",
            result["execution_time"],
            "seconds"
        )

    except Exception as error:

        print("Agent Error:", error)
