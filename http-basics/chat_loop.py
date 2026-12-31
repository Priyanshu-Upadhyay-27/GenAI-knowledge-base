from google import genai
from dotenv import load_dotenv
import time
load_dotenv()

client = genai.Client()


def report(label, interaction, seconds):
    u = interaction.usage.model_dump()          # same keys as the raw JSON
    print(f"{label}: {seconds:.1f}s | "
          f"input={u.get('total_input_tokens')} "
          f"output={u.get('total_output_tokens')} "
          f"thought={u.get('total_thought_tokens')} "
          f"cached={u.get('total_cached_tokens')} "
          f"total={u.get('total_tokens')}")

history = [
    {
        "type": "user_input",
        "content": [{"type": "text", "text": "I have 2 dogs in my house."}]
    }
]
start = time.perf_counter()
interaction1 = client.interactions.create(
    model="gemini-3.5-flash-lite",
    store=False,
    input=history
)
report("turn 1", interaction1, time.perf_counter() - start)
print("Response 1:", interaction1.steps[-1].content[0].text)

for step in interaction1.steps:
    history.append(step.model_dump())

history.append({
    "type": "user_input",
    "content": [{"type": "text", "text": "How many paws are in my house?"}]
})

start = time.perf_counter()
interaction2 = client.interactions.create(
    model="gemini-3.5-flash-lite",
    store=False,
    input=history
)
report("turn 2", interaction2, time.perf_counter() - start)
print("Response 2:", interaction2.steps[-1].content[0].text)

for step in interaction2.steps:
    history.append(step.model_dump())

history.append({
    "type": "user_input",
    "content": [{"type": "text", "text": "What are we talking about?"}]
})

start = time.perf_counter()
interaction3 = client.interactions.create(
    model="gemini-3.5-flash-lite",
    store=False,
    input=history
)
report("turn 3", interaction3, time.perf_counter() - start)
print("Response 3:", interaction3.steps[-1].content[0].text)





