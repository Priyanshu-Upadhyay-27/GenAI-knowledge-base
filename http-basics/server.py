import json
import socket

HOST, PORT = "127.0.0.1", 8000

def read_request(conn):
    """Read bytes from the connection until we have the full request"""
    data = b""
    # We keep reading until the blank line comes, as after it body will be present (according to standard format)
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(4096)
        if not chunk:
            break
        data += chunk

    head, _, body = data.partition(b"\r\n\r\n")
    lines = head.decode().split("\r\n")
    request_line = lines[0]

    # 2. turn header lines into a dict
    headers = {}

    for line in lines[1:]:
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()

    # 3. keep reading until we have Content-Length bytes of body
    length = int(headers.get("content-length", 0))
    while len(body) < length:
        chunk = conn.recv(4096)
        if not chunk:
            break
        body += chunk

    return request_line, headers, body