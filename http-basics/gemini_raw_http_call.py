import os
import time
import httpx
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = os.environ["GEMINI_MODEL"]
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"

headers = {"x-goog-api-key": API_KEY, "Content-Type": "application/json"}
body = {"model": MODEL, "input": "Explain tokens in one sentence."}
timeout = httpx.Timeout(connect=10, read=120, write=10, pool=10)

start = time.perf_counter()
try:
    r = httpx.post(URL, headers=headers, json=body, timeout=timeout)
except httpx.TimeoutException as e:
    print(type(e).__name__, f"after {time.perf_counter() - start:.1f}s")
    raise SystemExit(1)

elapsed = time.perf_counter() - start
print("status:", r.status_code)
print(f"time: {elapsed:.1f}s, size: {len(r.content)} bytes")
print(r.text)

data = r.json()

reply = ""
for step in data["steps"]:
    if step["type"] == "model_output":
        for part in step["content"]:
            if part["type"] == "text":
                reply += part["text"]

usage = data["usage"]
print("reply:", reply)
print("tokens in/out/total:",
      usage["total_input_tokens"], usage["total_output_tokens"], usage["total_tokens"])