def main():
    import socket
    
    # Trouver votre IP locale
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    mon_ip = s.getsockname()[0]
    s.close()
    
    print(f"")
    print(f"==============================")
    print(f"Donnez a P2 :")
    print(f"  HOST : {mon_ip}")
    print(f"  PORT : {PORT}")
    print(f"==============================")
    print(f"")

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)
    print(f"En attente de photos sur port {PORT}...")

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=traiter_client, args=(conn, addr))
        thread.daemon = True
        thread.start()

if __name__ == '__main__':
    main()