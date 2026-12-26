
from src.llm.llm_provider import OllamaLLM


print("Initializing Ollama LLM Provider...")

llm = OllamaLLM(
    model_name="qwen3:1.7b"
)

prompt = """
You are a grocery store assistant.

Answer this question using the information below.

Context:
The grocery store sells rice, lentils, cooking oil, flour,
sugar, salt, eggs, milk, and vegetables.

Question:
Does the store sell rice?

Give a short answer.
"""

print("\nSending prompt to Ollama...")

try:

    answer = llm.generate_response(prompt)

    print("\n--- LLM RESPONSE ---")
    print(answer)

    print("\nOllama LLM test completed!")

except Exception as error:

    print("\nLLM test failed!")
    print("Error:", error)
