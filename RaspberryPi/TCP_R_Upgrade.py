import socket
import struct
import time
from picamera2 import Picamera2, Preview
import RPi.GPIO as g
import cv2

def send_file(conn, data_bytes):
    conn.sendall(struct.pack(">I", len(data_bytes)))
    conn.sendall(data_bytes)

def send_int(conn, cnt):
    conn.sendall(struct.pack(">I", cnt))

def recv_file(conn):
    size_data = conn.recv(4)
    size = struct.unpack(">I", size_data)[0]
    received = b""
    while len(received) < size:
        packet = conn.recv(4096)
        if not packet:
            break
        received += packet
    return received

def take_picNsend(num):
    for cnt in range(num):
        
        print("----------------------------------------------")
        print("take"+str(cnt)+"picture")
        print('3')
        time.sleep(1)
        print('2')
        time.sleep(1)
        print('1')
        time.sleep(1)
        print('picStart')
        frame = picam2.capture_array()
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mirrored = cv2.flip(rgb_frame, 1)
        cv2.imwrite("/home/jjh/project/ws/images/capture"+str(cnt)+".jpg",mirrored)
        print('picDone')    
        with open("/home/jjh/project/ws/images/capture"+str(cnt)+".jpg", "rb") as f:
            img_data = f.read()
        send_file(conn,img_data)
        print(f"[SERVER] Sent {len(img_data)} bytes")  

#server
HOST = "0.0.0.0"  # 모든 인터페이스에서 연결 허용
PORT = 8000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(1)
print(f"[SERVER] Listening on {HOST}:{PORT}")


conn, addr = server.accept()
print(f"[SERVER] Connected by {addr}")

#gpio
g.setwarnings(False)
g.setmode(g.BCM)

#led
led = 18
g.setup(led, g.OUT)

#servo 
servo = 15
g.setup(servo, g.OUT)
servoPWM = g.PWM(servo,50)
servoPWM.start(0)

#camera
picam2 = Picamera2()
picam2.start_preview(Preview.QTGL)
picam2.start()

    
while True:
    cnt = int(input('enter words cnt : '))
    if cnt == 4444:
        break
    send_int(conn,cnt)
    take_picNsend(cnt) 
    
    

    text_data = recv_file(conn).decode("utf-8")
    print(f"[SERVER] Received text from client: {text_data}")
    if len(text_data) != 1:
        if text_data.lower() == 'led on':
            g.output(led, g.HIGH)
            print("led on")
        elif text_data.lower() == 'led off':
            g.output(led, g.LOW)
            print("led off")
        elif text_data.lower() == 'open':
            servoPWM.ChangeDutyCycle(3)
            print('opening the door')
            time.sleep(1)
        elif text_data.lower() == 'close':
            servoPWM.ChangeDutyCycle(12)
            print('clossing the door')
            time.sleep(1)
        elif text_data.lower() == 'q':
            print("quit")
            break
        else:
            print('commend not found')



    print('--------------------------')


conn.close()
server.close()
print("[SERVER] Connection closed")
