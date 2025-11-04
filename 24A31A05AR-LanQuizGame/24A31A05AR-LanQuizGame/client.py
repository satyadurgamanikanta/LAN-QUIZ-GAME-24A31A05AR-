# client.py

import socket
import json
import threading
import sys

# IMPORTANT: Replace 'SERVER_IP' with the actual LAN IP address of the computer running server.py
SERVER_IP = '127.0.0.1' 
PORT = 65432

# Global variable to hold the current question ID for sending answers
current_question_id = None

def receive_messages(client):
    """Thread function to continuously receive messages from the server."""
    global current_question_id
    try:
        while True:
            data = client.recv(4096).decode('utf-8')
            if not data:
                break
            
            # Attempt to parse as JSON (for questions/game events)
            try:
                msg = json.loads(data)
                
                if msg.get("type") == "question":
                    current_question_id = msg["number"]
                    print("\n" + "="*50)
                    print(f"| ❓ QUESTION {msg['number']}: {msg['text']}")
                    print("|")
                    for key, option in msg["options"].items():
                        print(f"|   ({key.upper()}) {option}")
                    print("="*50)
                    print("Enter your answer (A, B, C, or D) and press Enter:")
                    
                # You can add other message types (e.g., score updates) here
                
            except json.JSONDecodeError:
                # Regular text message
                print(f"\n[SERVER] {data}")
            
    except ConnectionResetError:
        print("\n[DISCONNECTED] The server closed the connection.")
    except Exception as e:
        print(f"\n[ERROR] An unexpected error occurred: {e}")
    finally:
        client.close()
        # Kill the program to prevent the input thread from hanging
        print("[CLOSED] Connection closed. Exiting.")
        sys.exit()

def send_answer(client, answer):
    """Sends a player's answer back to the server in a structured format."""
    global current_question_id
    if current_question_id is None:
        print("[INFO] Not currently expecting an answer.")
        return

    # Send answer as a JSON string
    answer_msg = json.dumps({
        "type": "answer",
        "question_id": current_question_id,
        "answer": answer
    })
    client.send(answer_msg.encode('utf-8'))
    # Reset question ID after sending the answer to prevent double-sending
    current_question_id = None
    print("[INFO] Answer sent. Waiting for server feedback...")

def start_client():
    """Connects to the server and handles user input."""
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        client.connect((SERVER_IP, PORT))
        print(f"[CONNECTED] Successfully connected to the Quiz Host at {SERVER_IP}:{PORT}")

        # Start a thread to listen for incoming messages from the server
        receive_thread = threading.Thread(target=receive_messages, args=(client,))
        receive_thread.daemon = True # Allows the main program to exit if it closes
        receive_thread.start()

        # Main thread handles user input
        while True:
            # The user is always prompted to enter something
            user_input = input("") 
            
            if user_input.lower() in ('a', 'b', 'c', 'd'):
                send_answer(client, user_input)
            elif user_input.lower() == 'quit':
                break
            else:
                # If it's not an answer, send it as a regular message (or ignore)
                print("Invalid input. Enter 'A', 'B', 'C', or 'D' for an answer, or 'quit' to exit.")
            
    except ConnectionRefusedError:
        print(f"\n[ERROR] Could not connect to the server at {SERVER_IP}:{PORT}.")
        print("Please ensure the server is running and the IP address is correct.")
    except Exception as e:
        print(f"\n[ERROR] An error occurred: {e}")
    finally:
        if 'client' in locals() and client._closed == False:
            client.close()
        print("[EXIT] Program finished.")

if __name__ == "__main__":
    start_client()