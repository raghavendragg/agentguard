from litellm import completion
import time

start_time = time.perf_counter()

response = completion(
    model="ollama_chat/qwen3:1.7b",
    api_base="http://localhost:11434",
    messages=[
        {
            "role": "user",
            "content": "Explain artificial intelligence in two sentences."
        }
    ],
    temperature=0.2,
    max_tokens=256,
    stream=False,
    timeout=120,
)

latency = time.perf_counter() - start_time

print("\n--- LLM Response ---")
print(response.choices[0].message.content)

print("\n--- Model Information ---")
print("Model:", response.model)
print("Finish reason:", response.choices[0].finish_reason)

print("\n--- Token Usage ---")
print("Input tokens:", response.usage.prompt_tokens)
print("Output tokens:", response.usage.completion_tokens)
print("Total tokens:", response.usage.total_tokens)

print("\n--- Performance ---")
print(f"Latency: {latency:.2f} seconds")