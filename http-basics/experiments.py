import json
import socket
import sys

HOST, PORT = "127.0.0.1", 8000


def make_request(method="POST", path="/chat", body=b'{"message": "hello"}',
                 length_delta=0, eol="\r\n", blank_line=True):
    head = (
        f"{method} {path} HTTP/1.1{eol}"
        f"Host: {HOST}:{PORT}{eol}"
        f"Content-Type: application/json{eol}"
        f"Content-Length: {len(body) + length_delta}{eol}"
        f"Connection: close{eol}"
    )
    if blank_line:
        head += eol
    return head.encode() + body


def send_raw(request_bytes, timeout=5):
    s = socket.create_connection((HOST, PORT), timeout=timeout)
    s.sendall(request_bytes)
    response = b""
    try:
        while True:
            chunk = s.recv(4096)
            if not chunk:
                break
            response += chunk
    except socket.timeout:
        print("!! timed out waiting for the server")
    finally:
        s.close()
    return response.decode(errors="replace")


experiments = {
    "baseline":         make_request(),
    "length_too_small": make_request(length_delta=-5),
    "length_too_big":   make_request(length_delta=10),
    "no_blank_line":    make_request(blank_line=False),
    "bare_newlines":    make_request(eol="\n"),
    "invalid_json":     make_request(body=b'{"message": hello}'),
    "wrong_path":       make_request(path="/chat2"),
    "wrong_method":     make_request(method="GET", body=b""),
    "big_body":         make_request(body=json.dumps({"message": "x" * 10000}).encode()),
}

if __name__ == "__main__":
    name = sys.argv[1]
    print(send_raw(experiments[name]))