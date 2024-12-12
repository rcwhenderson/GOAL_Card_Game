import socket
import ssl
import json
import threading
from gameboard import Gameboard
from tools import initialize
import tkinter as tk
from tkinter import messagebox
import queue

HOST = '127.0.0.1'
PORT = 12345

context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
context.load_verify_locations('server_cert.pem')

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
secure_client_socket = context.wrap_socket(client_socket, server_hostname=HOST)

# Create a shared message queue
message_queue = queue.Queue()

def receive_messages():
    while True:
        try:
            instructions = json.loads(secure_client_socket.recv(1024).decode('utf-8'))
            if instructions:
                print(f"Received from server: {instructions}")
                if gameboard.required_message == instructions["action"]:
                    gameboard.queue.put(instructions)
                else:
                    gameboard.act_on(instructions)
            else:
                print("Server disconnected.")
                break
        except Exception as e:
            print(f"Error receiving message: {e}")
            break

    # Gracefully shut down GUI if active
    if root.winfo_exists():
        messagebox.showinfo("Disconnected", "The server has disconnected. The application will now close.")
        root.quit()  # Exit Tkinter loop

try:
    print(f"Attempting to connect to {HOST}:{PORT}...")
    secure_client_socket.connect((HOST, PORT))
    print("Connected securely to the server.")
    
    player = secure_client_socket.recv(1024).decode('utf-8')
    print(f"Assigned player role: {player}")
    
    root, content, screen_width, screen_height, x_offset, y_offset = initialize()
    root.title(f"GOAL: The Card Game - {player}")
    
    gameboard = Gameboard(root, content, screen_width, screen_height, secure_client_socket, player, message_queue)

    receive_thread = threading.Thread(target=receive_messages, daemon=True)
    receive_thread.start()

    root.mainloop()

except Exception as e:
    print(f"Client error: {e}")
finally:
    secure_client_socket.close()
    print("Connection closed.")