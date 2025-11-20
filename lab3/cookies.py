# cookie_server.py (with reset option)
import socket

HOST = "127.0.0.1"
PORT = 9091

def handle_client(conn):
    request = conn.recv(1024).decode()
    print("📥 Request:\n", request)

    # Extract path from first request line
    first_line = request.splitlines()[0]
    path = first_line.split(" ")[1] if len(first_line.split(" ")) > 1 else "/"

    if path == "/reset":
        # Clear cookie
        response_body = "<h1>Cookie cleared! Next visit will be as a new user.</h1>"
        headers = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/html\r\n"
            "Set-Cookie: user=deleted; Max-Age=0\r\n\r\n"
        )
    else:
        if "Cookie:" in request:
            response_body = "<h1>Welcome back, user!</h1>"
            headers = "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n"
        else:
            response_body = "<h1>Welcome, new user!</h1>"
            headers = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: text/html\r\n"
                "Set-Cookie: user=User123\r\n\r\n"
            )

    conn.sendall((headers + response_body).encode())
    conn.close()

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()
    print(f"Serving Cookie demo on http://{HOST}:{PORT}")
    while True:
        conn, addr = s.accept()
        handle_client(conn)
