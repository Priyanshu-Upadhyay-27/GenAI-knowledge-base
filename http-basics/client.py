import json
import socket

HOST, PORT = "127.0.0.1", 8000

body_bytes = json.dumps({"message": "hello"}).encode()

request = (
    "POST /chat HTTP/1.1\r\n"
    f"Host: {HOST}:{PORT}\r\n"
    "Content-Type: application/json\r\n"
    f"Content-Length: {len(body_bytes)}\r\n"
    "Connection: close\r\n"
    "\r\n"
).encode() + body_bytes

s = socket.create_connection((HOST, PORT), timeout=5)
s.sendall(request)

# read until the server closes the connection
response = b""
while True:
    chunk = s.recv(4096)
    if not chunk:
        break
    response += chunk
s.close()

head, _, resp_body = response.decode().partition("\r\n\r\n")
print("=== response head ===")
print(head)
print("=== response body ===")
print(resp_body)
print("=== parsed ===")
print(json.loads(resp_body))