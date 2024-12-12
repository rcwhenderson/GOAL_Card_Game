import socket
import ssl
import threading
import queue
import time
import select
import json
from game import GOALGame

HOST = '127.0.0.1'
PORT = 12345
MAX_CONNECTIONS = 2

active_connections = 0
connection_lock = threading.Lock()
client_queues = {}

context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain(certfile="server_cert.pem", keyfile="server_key.pem")

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(5)
print(f"Server listening on {HOST}:{PORT}")

secure_socket = context.wrap_socket(server_socket, server_side=True)
true_dict = [True]

dict_addr = {}
dict_player = {}
list_sockets = []

def client_sender(client_socket, addr, client_queue):
    """
    Dedicated thread to handle message sending for the client.
    """
    try:
        while true_dict[0]:
            # Check and send any queued messages for this client
            while not client_queue.empty():
                message = client_queue.get_nowait()
                try:
                    print(f"Sending message to {addr}: {message}")
                    client_socket.sendall(message.encode('utf-8'))
                except Exception as e:
                    print(f"Error sending message to {addr}: {e}")
                    break
            time.sleep(0.1)  # Prevent excessive CPU usage in the sending loop
    except Exception as e:
        print(f"Error in sending thread for {addr}: {e}")
    finally:
        print(f"Exiting sending thread for {addr}.")

def handle_client(client_socket, addr):
    global active_connections

    list_sockets.append(client_socket)
    client_queue = queue.Queue()
    client_queues[addr] = client_queue

    with connection_lock:
        active_connections += 1
        print(f"Client connected from {addr}. Active connections: {active_connections}")
        player = "Player 1" if active_connections == 1 else "Player 2"
        client_queue.put(player)
        dict_player[addr] = player
        dict_addr[player] = addr

    # Start the sending thread for this client
    sending_thread = threading.Thread(target=client_sender, args=(client_socket, addr, client_queue))
    sending_thread.daemon = True
    sending_thread.start()

    try:
        while true_dict[0]:
            if active_connections == 2:
                if Game.ready < 999:
                    Game.ready += 1
                if Game.ready == 2:
                    Game.ready = 999
                    Game.start_game(dict_addr, client_queues)

                # Use select to check if there's data to read without blocking
                readable, _, _ = select.select([client_socket], [], [], 0.1)

                if readable:
                    # Receive data from the client
                    data = json.loads(client_socket.recv(1024).decode('utf-8'))
                    if not data:
                        print(f"Client {addr} disconnected.")
                        break
                    print(f"Received from {addr}: {data}")

                    # Offload act_on to a separate thread
                    act_on_thread = threading.Thread(target=Game.act_on, args=(data, dict_player[addr]))
                    act_on_thread.daemon = True
                    act_on_thread.start()

    except Exception as e:
        print(f"Error with client {addr}: {e}")
    finally:
        with connection_lock:
            disconnected_player = dict_player.get(addr)
            if disconnected_player:
                del dict_player[addr]
                print(f"{disconnected_player} ({addr}) has disconnected.")

        client_socket.close()
        with connection_lock:
            active_connections -= 1
            print(f"Client {addr} disconnected. Active connections: {active_connections}")
            del client_queues[addr]

        shutdown_server()

def shutdown_server():
    """
    Disconnect all clients and stop the server gracefully.
    """
    global active_connections
    with connection_lock:
        for client_socket in list_sockets:
            try:
                client_socket.close()
            except Exception as e:
                print(f"Error closing connection for a client: {e}")
    true_dict[0] = False
    Game.ready = 0
    if active_connections == 0:
        print("Server shutdown complete.")

max_connections_reached = False
Game = GOALGame()

while true_dict[0]:
    readable, _, _ = select.select([secure_socket], [], [], 1)

    if active_connections >= MAX_CONNECTIONS:
        if not max_connections_reached:
            print("Max connections reached. New clients must wait.")
            max_connections_reached = True
        time.sleep(1)
    else:
        if max_connections_reached:
            max_connections_reached = False

        if readable:
            client_socket, addr = secure_socket.accept()
            print(f"Accepted connection from {addr}")
            client_thread = threading.Thread(target=handle_client, args=(client_socket, addr))
            client_thread.start()