import socket

def run_client():
    host = "127.0.0.1"   # Change to server IP if on different machine
    port = 6000          # Same as server

    client_name = "Client of Prathita"  

    # Accept integer input
    client_number = int(input("Enter an integer (1–100): "))
    if not (1 <= client_number <= 100):
        print("❌ Number must be between 1 and 100.")
        return

    # Create socket & connect
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((host, port))

    # Send data
    message = f"{client_name},{client_number}"
    client_socket.send(message.encode())

    # Receive reply
    data = client_socket.recv(1024).decode()
    server_name, server_number = data.split(",")
    server_number = int(server_number)

    # Display result
    print("\n--- Exchange ---")
    print(f"Client Name   : {client_name}")
    print(f"Server Name   : {server_name}")
    print(f"Client Number : {client_number}")
    print(f"Server Number : {server_number}")
    print(f"Sum           : {client_number + server_number}")

    client_socket.close()

if __name__ == "__main__":
    run_client()
