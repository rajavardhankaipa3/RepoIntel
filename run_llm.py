
from backend.intelligence.llm_client import LLMClient


try:

    llm = LLMClient()

    response = llm.generate(
        "Explain Python dependency graphs in two sentences."
    )

    print("Gemini connection successful!")
    print(response)

except Exception as error:

    print("LLM Error:", error)
