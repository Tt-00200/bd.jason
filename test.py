import socket

with open("photos/katy.jpeg", "rb") as f:
    image_data = f.read()

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(('127.0.0.1', 8888))
client.sendall(image_data)
client.shutdown(socket.SHUT_WR)
reponse = client.recv(1024)
print(f"Reponse : {reponse.decode()}")
client.close()