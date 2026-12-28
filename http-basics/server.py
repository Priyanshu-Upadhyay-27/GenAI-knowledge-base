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
    body = body[:length]

    return request_line, headers, body

def build_response(status, reason, payload):
    """Build the raw text of an HTTP response with a JSON body."""
    body_bytes = json.dumps(payload).encode()
    head = (
        f"HTTP/1.1 {status} {reason}\r\n"
        "Content-Type: application/json\r\n"
        f"Content-Length: {len(body_bytes)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    )
    return head.encode() + body_bytes


def handle(method, path, body):
    if method == "GET" and path == "/hello":
        return build_response(200, "OK", {"message": "Hello from my own server"})

    if method == "POST" and path == "/chat":
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            return build_response(400, "Bad Request", {"error": "Body is not valid JSON"})
        return build_response(200, "OK", {"reply": f"you said: {data.get('message', '')}"})

    return build_response(404, "Not Found", {"error": "No such route"})


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"Listening on http://{HOST}:{PORT}")

    while True:
        conn, addr = server.accept()          # waits here for a client
        with conn:
            request_line, headers, body = read_request(conn)
            print("---- raw request line:", request_line)
            print("---- headers:", headers)
            print("---- body:", body)

            if not request_line:              # client connected and sent nothing
                continue
            method, path, version = request_line.split()
            conn.sendall(handle(method, path, body))


if __name__ == "__main__":
    main()