# windows_client_receive.py
import socket
import struct
from usingModelFunc import detect_hands 
from tts import ttsText
import os

def send_with_size(sock, data_bytes):
    try:
        sock.sendall(struct.pack(">I", len(data_bytes)))
        sock.sendall(data_bytes)
        print(f"[INFO] Sent {len(data_bytes)} bytes")
    except Exception as e:
        print(f"[ERROR] Failed to send with size: {e}")


def recv_with_size(sock):
    try:
        size_data = sock.recv(4)
        size = struct.unpack(">I", size_data)[0]
        received = b""
        while len(received) < size:
            packet = sock.recv(4096)
            if not packet:
                break
            received += packet
        print(f"[INFO] Received {len(received)} bytes")
        return received
    except Exception as e:
        print(f"[ERROR] Failed to receive with size: {e}")
        return None


def recv_int(conn: socket.socket):
    try:
        data = b""
        while len(data) < 4:
            packet = conn.recv(4 - len(data))
            if not packet:
                print("[WARN] Connection closed or no data received.")
                return None
            data += packet

        value = struct.unpack(">I", data)[0]  
        print(f"[INFO] Received int: {value}")
        return value

    except Exception as e:
        print(f"[ERROR] Failed to receive int: {e}")
        return None

def receive_images(sock,i):
    size_data = sock.recv(4)
    size = struct.unpack(">I", size_data)[0]
    received = b""
    while len(received) < size:
        packet = sock.recv(4096)
        if not packet:
            break
        received += packet
    with open("test/received"+str(i)+".jpg", "wb") as f:
        f.write(received)
        
HOST = "172.30.1.179"  
PORT = 8000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))
print("[CLIENT] Connected to Raspberry Pi")


totalResult = ""

while True:
    cnt = recv_int(client)
    print(type(cnt))
    for i in range(cnt):
        receive_images(client,i)
        label = detect_hands("test/received"+str(i)+".jpg")

        if label == "2":
            totalResult += " "
        else:
            totalResult += label

        
    if totalResult == "":
        ttsText("No sign detected")
    elif totalResult.lower() == "q":
        ttsText("The detected sign is quit")
        break
    else:
        print(f"[CLIENT] Sent totalResult to server: {totalResult}")
        if totalResult.lower() == "lh":
            ttsText("The detected sign is LED ON")
            totalResult = "led on"
        elif totalResult.lower() == "ll":
            ttsText("The detected sign is LED OFF")
            totalResult = "led off"
        elif totalResult.lower() == "mh":
            ttsText("The detected sign is open the door")
            totalResult = "open"
        elif totalResult.lower() == "ml":
            ttsText("The detected sign is close the door")
            totalResult = "close"
        else:
            ttsText(totalResult)
    
    send_with_size(client, totalResult.encode("utf-8"))
    totalResult = ""

        
client.close()