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
print("------------------------------------------------------------------------------------------")

def call(url=URL, headers=headers, body=body, timeout=timeout):
    start = time.perf_counter()
    try:
        r = httpx.post(url, headers=headers, json=body, timeout=timeout)
    except httpx.TimeoutException as e:
        print(type(e).__name__, f"after {time.perf_counter() - start:.1f}s")
        return
    print(r.status_code, f"{time.perf_counter() - start:.1f}s")
    print(r.text[:500])        # only the first 500 characters

print("-------------------------------------------First Error-----------------------------------------")
# 1. Wrong API key: the header exists, but the value is fake
call(headers={"x-goog-api-key": "this-is-wrong", "Content-Type": "application/json"})
print("-------------------------------------------Second Error----------------------------------------")

# 2. Missing API key: no key header at all
call(headers={"Content-Type": "application/json"})
print("-------------------------------------------Third Error----------------------------------------")

# 3. Wrong model name: a model that doesn't exist
call(body={"model": "gemini-does-not-exist", "input": "hi"})
print("-------------------------------------------Fourth Error----------------------------------------")

# 4. Missing field: the body has no "input"
call(body={"model": MODEL})
print("-------------------------------------------Fifth Error----------------------------------------")

# 5. Wrong type: "input" should be text, and here it's a number
call(body={"model": MODEL, "input": 123})
print("-------------------------------------------Sixth Error----------------------------------------")

# 6. Tiny timeout: the server can't possibly answer in 1 millisecond
call(timeout=httpx.Timeout(0.001))
print("-------------------------------------------Seventh Error----------------------------------------")

# 7. Wrong path: a URL that doesn't exist
call(url=URL + "x")








