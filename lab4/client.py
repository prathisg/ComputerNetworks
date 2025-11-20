import cv2
import socket
import struct
import numpy as np

# --- Config ---
LISTEN_IP = "0.0.0.0"
PORT = 5005

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((LISTEN_IP, PORT))
    buffer = {}

    while True:
        packet, addr = sock.recvfrom(65536)
        if len(packet) < 9:
            continue

        header = packet[:9]
        payload = packet[9:]
        frame_id, seq, total_chunks, last = struct.unpack('!IHHB', header)

        if frame_id not in buffer:
            buffer[frame_id] = {"chunks": {}, "total": total_chunks}

        buffer[frame_id]["chunks"][seq] = payload

        if len(buffer[frame_id]["chunks"]) == buffer[frame_id]["total"]:
            parts = [buffer[frame_id]["chunks"][s] for s in sorted(buffer[frame_id]["chunks"].keys())]
            data = b"".join(parts)
            arr = np.frombuffer(data, dtype=np.uint8)
            frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            if frame is not None:
                cv2.imshow("UDP Video Stream", frame)
            buffer.pop(frame_id)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    sock.close()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
