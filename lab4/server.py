import cv2
import socket
import struct
import time

# --- Config ---
SERVER_IP = "127.0.0.1"   # change to client IP if running on different machine
SERVER_PORT = 5005
CHUNK_SIZE = 4096
FPS = 20

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    cap = cv2.VideoCapture("sample2.mp4")  # use 0 for webcam

    frame_id = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # Resize for bandwidth
        frame = cv2.resize(frame, (320, 240))

        # Encode as JPEG
        ret, jpg = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
        data = jpg.tobytes()

        # Split into chunks
        total_chunks = (len(data) + CHUNK_SIZE - 1) // CHUNK_SIZE
        for seq in range(total_chunks):
            start = seq * CHUNK_SIZE
            chunk = data[start:start + CHUNK_SIZE]
            last = 1 if seq == total_chunks - 1 else 0
            header = struct.pack('!IHHB', frame_id, seq, total_chunks, last)
            packet = header + chunk
            sock.sendto(packet, (SERVER_IP, SERVER_PORT))
            time.sleep(0.0005)

        frame_id += 1
        time.sleep(1.0 / FPS)

    cap.release()
    sock.close()

if __name__ == "__main__":
    main()
