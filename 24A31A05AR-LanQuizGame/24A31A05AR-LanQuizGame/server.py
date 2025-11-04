# server.py - Controls the game flow, networking, and scoring.

import socket
import threading
import json
import time
import random

# --- Configuration ---
HOST = '0.0.0.0'
PORT = 65432
MAX_PLAYERS = 2 
QUESTIONS_PER_ROUND = 10 
SCORE_TIMEOUT_SECONDS = 10 # Time allowed for players to submit an answer

# --- Global Game State ---
clients = {} # {conn: addr}
players = {} # {addr: {"score": 0, "round_score": 0, "name": "Player X", "answered_questions": set(), "conn": conn}}
all_questions = [] 
game_in_progress = False

def load_questions():
    """Loads questions from the JSON file."""
    global all_questions
    try:
        with open('questions.json', 'r') as f:
            all_questions = json.load(f)
        print(f"[INFO] Loaded {len(all_questions)} questions.")
        if len(all_questions) < QUESTIONS_PER_ROUND:
             print(f"[ERROR] Not enough questions in the file! Need at least {QUESTIONS_PER_ROUND}.")
             exit()
    except FileNotFoundError:
        print("[ERROR] 'questions.json' not found. Please create it.")
        exit()
    except json.JSONDecodeError:
        print("[ERROR] 'questions.json' is not valid JSON.")
        exit()

def broadcast(message):
    """Sends a message to all connected clients."""
    for conn in clients:
        try:
            # Check if the connection is still active before sending
            conn.send(message.encode('utf-8'))
        except socket.error:
            # This handles cases where sending fails (e.g., client closed abruptly)
            pass

def game_loop():
    """Runs the main quiz game sequence in continuous 10-question rounds."""
    global game_in_progress
    game_in_progress = True

    while True: # Main loop for repeated rounds
        
        # 1. Prepare the Round
        # Randomly select QUESTIONS_PER_ROUND unique questions
        try:
            current_round_questions = random.sample(all_questions, QUESTIONS_PER_ROUND)
        except ValueError:
            broadcast("\n[FATAL] Cannot start round: Not enough unique questions in the question bank.")
            time.sleep(5)
            continue
        
        print(f"[GAME] Starting a new {QUESTIONS_PER_ROUND}-Question Challenge!")
        broadcast(f"\n*** New Round Starting: {QUESTIONS_PER_ROUND}-Question Challenge! ***\n")
        time.sleep(3)

        # 2. Reset Player States for the Round
        for addr in players:
             players[addr]["round_score"] = 0
             # Clear the set of answered questions for the new round
             players[addr]["answered_questions"] = set() 

        # 3. Run the Questions
        for i, q_data in enumerate(current_round_questions):
            q_num = i + 1
            print(f"[GAME] Sending Question {q_num} (ID: {q_data['id']})")
            
            # Prepare question message for client (include the unique ID for scoring)
            question_msg = json.dumps({
                "type": "question",
                "id": q_data["id"], 
                "number": q_num,
                "text": q_data["question"],
                "options": q_data["options"]
            })
            
            broadcast(question_msg)
            
            # Wait for answers
            time.sleep(SCORE_TIMEOUT_SECONDS)
            
            # Announce correct answer
            answer_msg = f"\n--> Time's up! The correct answer was **{q_data['answer'].upper()}**\n"
            broadcast(answer_msg)
            time.sleep(3)

        # 4. End of Round Summary
        print("[GAME] Round finished. Summarizing scores.")
        
        # --- Round Leaderboard ---
        round_scores = sorted(players.values(), key=lambda p: p['round_score'], reverse=True)
        results_msg = "\n*** ROUND RESULTS ***\n"
        for rank, player_data in enumerate(round_scores):
            results_msg += f"{rank + 1}. {player_data['name']}: {player_data['round_score']} points (Round)\n"
        
        # --- Cumulative Leaderboard (NEW FEATURE) ---
        cumulative_scores = sorted(players.values(), key=lambda p: p['score'], reverse=True)
        results_msg += "\n*** CUMULATIVE LEADERBOARD ***\n"
        for rank, player_data in enumerate(cumulative_scores):
            results_msg += f"{rank + 1}. {player_data['name']}: {player_data['score']} points (Total)\n"
            
        results_msg += "\nStarting the next 10-Question Challenge in 15 seconds..."
        broadcast(results_msg)
        
        # Pause before the next round starts
        time.sleep(15)
        
        
def handle_client(conn, addr):
    """Handles communication and quiz answers for a single client."""
    player_name = f"Player {addr[1]}" 
    
    # Initialize player data structure 
    players[addr] = {
        "score": 0,             # Cumulative lifetime score
        "round_score": 0,       # Score for the current 10-question round
        "name": player_name, 
        "answered_questions": set(), 
        "conn": conn 
    }
    
    print(f"[NEW CONNECTION] {player_name} ({addr}) connected.")
    clients[conn] = addr
    
    conn.send(f"Welcome, {player_name}! Waiting for {MAX_PLAYERS - len(clients)} more players...".encode('utf-8'))
    broadcast(f"[JOIN] {player_name} has joined the game! ({len(clients)}/{MAX_PLAYERS} connected)")
    
    # Check if enough players have joined to start
    if len(clients) == MAX_PLAYERS and not game_in_progress:
        game_thread = threading.Thread(target=game_loop)
        game_thread.start()

    try:
        while True:
            # We use a large buffer size for receiving messages
            data = conn.recv(4096).decode('utf-8') 
            if not data:
                break
            
            # --- Handle Quiz Answers ---
            try:
                msg = json.loads(data)
                if msg.get("type") == "answer" and game_in_progress:
                    q_id = msg["question_id"]
                    answer = msg["answer"].lower()
                    
                    # Prevent double-answering the same question in the round
                    if q_id in players[addr]["answered_questions"]:
                        conn.send("You have already submitted an answer for this question.".encode('utf-8'))
                        continue
                        
                    # Find the question data using the ID
                    q_data = next((q for q in all_questions if q["id"] == q_id), None)

                    if q_data:
                        players[addr]["answered_questions"].add(q_id)
                        
                        if q_data["answer"] == answer:
                            players[addr]["score"] += q_data["points"]
                            players[addr]["round_score"] += q_data["points"]
                            conn.send(f"[SCORE] Correct! (+{q_data['points']} pts). Round Total: {players[addr]['round_score']}".encode('utf-8'))
                        else:
                            conn.send(f"[SCORE] Incorrect. The answer was {q_data['answer'].upper()}.".encode('utf-8'))
                    else:
                         conn.send("Error: Question ID not found.".encode('utf-8'))
                            
            except json.JSONDecodeError:
                # Regular text message (for debugging or chat)
                print(f"[{player_name}] says: {data}")
            
    except ConnectionResetError:
        print(f"[DISCONNECTED] {player_name} ({addr}) forcibly closed the connection.")
    except socket.error:
         print(f"[DISCONNECTED] {player_name} ({addr}) experienced a socket error and disconnected.")
    finally:
        # Clean up the connection and player state
        if conn in clients:
            del clients[conn]
        if addr in players:
            del players[addr]
        
        try:
            conn.close()
        except:
            pass # Socket might already be closed
            
        broadcast(f"[LEAVE] {player_name} has left the game. Waiting for players to reach {MAX_PLAYERS}.")
        print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 2}")

def start_server():
    """Sets up and starts the server listener."""
    load_questions()
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        # Allows reuse of the address, preventing "Address already in use" errors
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
    except OSError as e:
        print(f"[FATAL ERROR] Cannot bind to port {PORT}. Is another server running? Error: {e}")
        exit()
        
    server.listen()
    
    # Get local IP for display
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1)) 
        local_ip = s.getsockname()[0]
    except Exception:
        local_ip = '127.0.0.1' 
    finally:
        s.close()

    print(f"[LISTENING] Server is listening on IP: **{local_ip}**, Port: **{PORT}**")
    print(f"Waiting for {MAX_PLAYERS} players to start the quiz...")

    while True:
        try:
            conn, addr = server.accept()
            # Start a new thread for each client
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.daemon = True # Allow server to close if main process is killed
            thread.start()
        except KeyboardInterrupt:
            print("\n[SHUTDOWN] Server shutting down...")
            server.close()
            break
        except Exception as e:
            print(f"[ERROR] Exception during connection acceptance: {e}")

if __name__ == "__main__":
    start_server()
