import socket
import threading
from Crypto.Cipher import AES
from Crypto.Hash import SHA256

def get_key(password):
    return SHA256.new(password.encode()).digest()[:16]

def encrypt(message, key):
    cipher = AES.new(key, AES.MODE_CFB)
    ciphertext = cipher.encrypt(message.encode())
    return cipher.iv + ciphertext

def decrypt(ciphertext, key):
    iv = ciphertext[:16]
    data = ciphertext[16:]
    cipher = AES.new(key, AES.MODE_CFB, iv=iv)
    return cipher.decrypt(data).decode()

KEY = get_key("mat_khau_nhom_2") 

def receive_messages(sock):
    while True:
        try:
            data = sock.recv(1024)
            if not data:
                break
            decrypted_msg = decrypt(data, KEY)
            print(f"\n[Tin nhắn]: {decrypted_msg}")
            print("Nhập nội dung: ", end="", flush=True)
        except:
            break

def start_app():
    mode = input("Chọn chế độ (S: Server / C: Client): ").strip().upper()
    
    if mode == 'S':
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind(('127.0.0.1', 5050))
        server.listen(1)
        print("Đang đợi kết nối...")
        conn, addr = server.accept()
        print(f"Đã kết nối.")
        
        threading.Thread(target=receive_messages, args=(conn,), daemon=True).start()
        
        while True:
            msg = input("Nhập nội dung: ")
            if msg.lower() == 'exit': break
            conn.send(encrypt(msg, KEY))
            
    elif mode == 'C':
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            client.connect(('127.0.0.1', 5050))
            print("Đã kết nối.")
        except:
            print("Lỗi: Server chưa mở!")
            return

        threading.Thread(target=receive_messages, args=(client,), daemon=True).start()
        
        while True:
            msg = input("Nhập nội dung: ")
            if msg.lower() == 'exit': break
            client.send(encrypt(msg, KEY))

if __name__ == "__main__":
    start_app()