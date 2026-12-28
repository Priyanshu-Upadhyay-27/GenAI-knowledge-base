# from google import genai
# from dotenv import load_dotenv
# load_dotenv()
#
# client = genai.Client()
#
# interaction = client.interactions.create(
#     model="gemini-helium",
#     input="Explain how AI works in a few words"
# )
# print(interaction.output_text)
################################################################################################

"""Using httpx to send a request in the standard http format and getting a response"""
import os
import httpx
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = os.environ["GEMINI_MODEL"]
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

headers = {"x-goog-api-key": API_KEY, "Content-Type": "application/json"}
body = {"contents": [{"parts": [{"text": "Explain tokens in one sentence."}]}]}

r = httpx.post(URL, headers=headers, json=body, timeout=30)
print(r.status_code)
print(r.text)          # the raw response, before any parsing



"""Streaming Text"""
# from google import genai
# from dotenv import load_dotenv
#
# load_dotenv()
#
# client = genai.Client()
#
# stream = client.interactions.create(
#     model="gemini-helium",
#     input="Explain how AI works",
#     stream=True
# )
# for event in stream:
#     print(event)

"""Image Generation"""
import base64
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-nano-banana-3",
    input="Generate an image of a futuristic city skyline at sunset",
)

with open("generated_image.png", "wb") as f:
    f.write(base64.b64decode(interaction.output_image.data))
