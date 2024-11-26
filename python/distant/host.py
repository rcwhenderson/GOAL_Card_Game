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

# Shared resources
active_connections = 0
connection_lock = threading.Lock()
client_queues = {}  # Map client addresses to their queues

# SSL Setup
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

# Function to handle individual client connections
def handle_client(client_socket, addr):
    global active_connections

    list_sockets.append(client_socket)
    # Create a queue for this client
    client_queue = queue.Queue()
    client_queues[addr] = client_queue

    with connection_lock:
        active_connections += 1
        print(f"Client connected from {addr}. Active connections: {active_connections}")
        player = "Player 1" if active_connections == 1 else "Player 2"
        client_queue.put(player)
        dict_player[addr] = player
        dict_addr[player] = addr

    try:
        while True:
            if active_connections == 2:
                Game.ready += 1
                if Game.ready == 2:
                    Game.start_game(dict_addr, client_queues)
                
                # Use select to check if there's data to read without blocking
                readable, _, _ = select.select([client_socket], [], [], 0.1)  # 1-second timeout
                
                if readable:
                    # Receive data from the client (non-blocking)
                    data = json.loads(client_socket.recv(1024).decode('utf-8'))
                    if not data:
                        print(f"Client {addr} disconnected.")
                        break
                    print(f"Received from {addr}: {data}")

                    Game.act_on(data, dict_player[addr])
                    Game.send(Game.active_player, {"action": "interact"})
                
                # Check and send any queued messages for this client
                while not client_queue.empty():
                    message = client_queue.get_nowait()
                    print(f"Sending message to {addr}: {message}")
                    client_socket.sendall(message.encode('utf-8'))
                
                # Optional: Add a short sleep to prevent CPU overload
                time.sleep(0.1)  # Small delay to allow the server to continue processing other things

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
            del client_queues[addr]  # Remove the client's queue
        
        shutdown_server()

# Function to shut down the server and disconnect all clients
def shutdown_server():
    global active_connections
    with connection_lock:
        # Close all client sockets
        for client_socket in list_sockets:
            try:
                client_socket.close()
            except Exception as e:
                print(f"Error closing connection for a client: {e}")
    true_dict[0] = False
    if active_connections == 0:
        print("Server shutdown complete.")

max_connections_reached = False  # Flag to track if max connections are reached

Game = GOALGame()

while true_dict[0]:
    # Use select to check if there's a new connection without blocking
    readable, _, _ = select.select([secure_socket], [], [], 1)  # 1-second timeout

    # Check if the max connections limit has been reached
    if active_connections >= MAX_CONNECTIONS:
        if not max_connections_reached:
            print("Max connections reached. New clients must wait.")
            max_connections_reached = True
        # If max connections reached, simply skip the connection acceptance logic
        time.sleep(1)  # Prevent busy-looping
    else:
        # If there are available slots, reset the flag and try accepting a new connection
        if max_connections_reached:
            max_connections_reached = False

        if readable:  # Check if the server socket is ready for accepting new clients
            client_socket, addr = secure_socket.accept()
            print(f"Accepted connection from {addr}")

            # Start client handling in a new thread
            client_thread = threading.Thread(target=handle_client, args=(client_socket, addr))
            client_thread.start()