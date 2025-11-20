import socket
import random

def run_server():
    host = "127.0.0.1"   # localhost (use actual IP if on different machines)
    port = 6000          # port > 5000

    server_name = "Server of Number_Sum"  # change to your name

    # Create TCP socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((host, port))
    server_socket.listen(1)
    print(f"✅ Server listening on {host}:{port}")

    while True:
        conn, addr = server_socket.accept()
        print(f"🔗 Connection from {addr}")

        # Receive client message
        data = conn.recv(1024).decode()
        if not data:
            break

        client_name, client_number = data.split(",")
        client_number = int(client_number)

        if not (1 <= client_number <= 100):
            print("❌ Invalid number received. Closing server.")
            conn.close()
            break

        # Server chooses its number
        server_number = random.randint(1, 100)

        # Display exchange
        print("\n--- Exchange ---")
        print(f"Client Name   : {client_name}")
        print(f"Server Name   : {server_name}")
        print(f"Client Number : {client_number}")
        print(f"Server Number : {server_number}")
        print(f"Sum           : {client_number + server_number}")

        # Send reply
        reply = f"{server_name},{server_number}"
        conn.send(reply.encode())

        conn.close()

    server_socket.close()

if __name__ == "__main__":
    run_server()
