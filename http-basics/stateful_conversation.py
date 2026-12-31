# The model itself remembers nothing between requests. Someone has to show it the earlier conversation every time.
# Stateless means you do the showing. Stateful means Google does it for you.
import os
import time
import httpx
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = "gemini-3.5-flash-lite"
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"

headers = {"x-goog-api-key": API_KEY, "Content-Type": "application/json"}
timeout = httpx.Timeout(connect=10, read=120, write=10, pool=10)


def ask(text, previous_id=None):
    body = {"model": MODEL, "input": text}
    if previous_id:
        body["previous_interaction_id"] = previous_id

    start = time.perf_counter()
    r = httpx.post(URL, headers=headers, json=body, timeout=timeout)
    elapsed = time.perf_counter() - start
    if r.status_code != 200:
        print("STATUS:", r.status_code)
        print(r.text[:500])
        r.raise_for_status()
    data = r.json()
    data = r.json()

    reply = ""
    for step in data["steps"]:
        if step["type"] == "model_output":
            for part in step["content"]:
                if part["type"] == "text":
                    reply += part["text"]

    u = data["usage"]
    print(f"[{elapsed:.1f}s] input={u['total_input_tokens']} "
          f"output={u['total_output_tokens']} cached={u['total_cached_tokens']}")
    return reply, data["id"]


reply1, id1 = ask("I have 2 dogs in my house.")
print("Response 1:", reply1)

reply2, id2 = ask("How many paws are in my house?", previous_id=id1)
print("Response 2:", reply2) # this code doesn't have any history list!!.

reply3, id3 = ask("What were we talking about?", previous_id=id2)
print("Response 3:", reply3) # the state will be saved for a day and then it will be deleted, as I am on free tier.
