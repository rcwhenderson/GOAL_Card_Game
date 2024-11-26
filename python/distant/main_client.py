import socket
import ssl
import json
import threading
from gameboard import initialize, Gameboard
import tkinter as tk
from tkinter import messagebox

HOST = '127.0.0.1'
PORT = 12345

# SSL context setup
context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
context.load_verify_locations('server_cert.pem')

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
secure_client_socket = context.wrap_socket(client_socket, server_hostname=HOST)

# Function to continuously receive messages from the server
def receive_messages():
    while True:
        try:
            instructions = json.loads(secure_client_socket.recv(1024).decode('utf-8'))
            if instructions:
                print(f"Received from server: {instructions}")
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

# Main execution block
try:
    print(f"Attempting to connect to {HOST}:{PORT}...")
    secure_client_socket.connect((HOST, PORT))
    print("Connected securely to the server.")
    
    # Receive player information (P1 or P2)
    player = secure_client_socket.recv(1024).decode('utf-8')
    print(f"Assigned player role: {player}")
    
    # Initialize GUI or other components
    root, content, screen_width, screen_height, x_offset, y_offset = initialize(secure_client_socket)
    root.title(f"GOAL: The Card Game - {player}")
    
    gameboard = Gameboard(root, content, screen_width, screen_height, secure_client_socket, player)

    # Start the receive thread to handle incoming messages
    receive_thread = threading.Thread(target=receive_messages, daemon=True)
    receive_thread.start()

    # Start the Tkinter mainloop (or your own event loop)
    root.mainloop()

except Exception as e:
    print(f"Client error: {e}")
finally:
    # Close the socket when done
    secure_client_socket.close()
    print("Connection closed.")