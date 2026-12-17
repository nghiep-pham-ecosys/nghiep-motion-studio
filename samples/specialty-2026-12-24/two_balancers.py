"""Two toy load balancers on localhost: one forwards bytes (layer 4), one reads HTTP (layer 7).

Run: python3 two_balancers.py   (standard library only, no AWS account, nothing leaves this machine)

This is not how AWS builds its load balancers. It shows one difference: what a balancer can decide on when it
only sees a connection, and when it reads each request.
"""
import socket
import threading


def serve(handle):
    """Listen on a free local port and run handle(connection) in a thread for every connection."""
    listener = socket.create_server(("127.0.0.1", 0))

    def loop():
        while True:
            connection, _ = listener.accept()
            threading.Thread(target=handle, args=(connection,), daemon=True).start()

    threading.Thread(target=loop, daemon=True).start()
    return listener.getsockname()


def read_head(connection):
    """The request line and headers of one request, or '' when the client is done."""
    data = b""
    while b"\r\n\r\n" not in data:
        more = connection.recv(1)
        if not more:
            return ""
        data += more
    return data.decode()


def target(name):
    def handle(connection):
        while head := read_head(connection):
            seen = "yes" if "X-Forwarded-For" in head else "no"
            body = f"{name:<9} X-Forwarded-For: {seen}"
            connection.sendall(f"HTTP/1.1 200 OK\r\nContent-Length: {len(body)}\r\n\r\n{body}".encode())
    return serve(handle)


def ask(connection, path):
    connection.sendall(f"GET {path} HTTP/1.1\r\nHost: shop.example\r\n\r\n".encode())
    head = read_head(connection)
    length = int(head.split("Content-Length: ")[1].split("\r\n")[0])
    return connection.recv(length, socket.MSG_WAITALL).decode()


def pipe(source, sink):
    while data := source.recv(4096):
        sink.sendall(data)


def layer4(targets):
    def handle(client):
        chosen = socket.create_connection(targets[0])  # chosen once per connection
        threading.Thread(target=pipe, args=(chosen, client), daemon=True).start()
        pipe(client, chosen)  # bytes only, the path is never read
    return serve(handle)


def layer7(rules, default):
    def handle(client):
        while head := read_head(client):
            path = head.split()[1]  # read for every request
            address = next((t for start, t in rules.items() if path.startswith(start)), default)
            with socket.create_connection(address) as chosen:
                chosen.sendall(head.replace("\r\n\r\n", "\r\nX-Forwarded-For: 127.0.0.1\r\n\r\n").encode())
                reply = read_head(chosen)
                length = int(reply.split("Content-Length: ")[1].split("\r\n")[0])
                client.sendall(reply.encode() + chosen.recv(length, socket.MSG_WAITALL))
    return serve(handle)


if __name__ == "__main__":
    api, images = target("api-1"), target("images-1")
    balancers = {"layer 4, reads no HTTP": layer4([api, images]),
                 "layer 7, reads the path": layer7({"/images": images}, default=api)}
    for name, address in balancers.items():
        print(f"{name}: one connection, two requests")
        with socket.create_connection(address) as client:
            for path in ("/orders/7", "/images/cat"):
                print(f"  GET {path:<12} answered by {ask(client, path)}")
