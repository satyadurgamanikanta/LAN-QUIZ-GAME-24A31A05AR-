# 🌐 Python LAN Quiz Game: 10-Question Challenge

A **multi-threaded, LAN-based quiz application** built in Python using only the standard library (`socket`, `threading`, `json`).  
Play live quiz battles across your local network with automatic leaderboards and endless rounds!

---

## 🎯 Overview

The project follows a simple **Server–Client architecture**:

| Component            |        File      |                                       Role                                        |
|----------------------|------------------|-----------------------------------------------------------------------------------|
| **Server (Host)**    | `server.py`      | Manages connections, loads questions, handles game flow, and broadcasts scores.   |
| **Client (Player)**  | `client.py`      | Connects to the server, displays questions, accepts answers, and sends responses. |
| **Data**             | `questions.json` | Contains the question bank.                                                       |


## ✨ Key Features

- **🔗 LAN Connectivity (TCP):** Reliable communication over local Wi-Fi or Ethernet.  
- **🧵 Multi-Threading:** Each player connection runs on a separate thread for smooth performance.  
- **♻️ Continuous Challenges:** Randomly selects **10 unique questions** for every round.  
- **🏆 Dual Leaderboards:**  
  - *Round Results* — scores from the latest 10-question challenge.  
  - *Cumulative Leaderboard* — total scores across all games.  
- **⚙️ Configurable:** Easily modify player count or question count in `server.py` using:  
python
  MAX_PLAYERS = 2
  QUESTIONS_PER_ROUND = 10


## 📂 Project Structure

📁 Python-LAN-Quiz-Game
├── server.py          # Host - runs the main quiz logic
├── client.py          # Player interface
├── questions.json     # Question bank
└── README.md          # Documentation


---

## ⚙️ Setup & Usage

### 🧩 Prerequisites

- Python **3.x** installed on all machines (Server + Clients).  
- All devices must be on the **same LAN network** (Wi-Fi or wired).  
- All three files (`server.py`, `client.py`, `questions.json`) in the **same folder**.

---

### 🖥️ Step 1: Find the Server IP

On the **host machine**, open a terminal and type:

- **Windows:** `ipconfig`  
- **macOS/Linux:** `ifconfig` or `ip addr`

Copy the local IPv4 address (e.g., `192.168.1.50`).

---

### 🔧 Step 2: Configure Clients

On each **client machine**, open `client.py` and update:

```python
SERVER_IP = '192.168.1.50'   # Replace with your server's IP
PORT = 65432
```

Save and close the file.

---

### 🚀 Step 3: Start the Server

On the **server machine**, run:
```bash
python server.py
```
The server will begin listening for connections and display its IP/port.

---

### 🎮 Step 4: Connect Clients

On each **client machine**, run:
```bash
python client.py
```
Clients will show a `[CONNECTED]` message and wait for the quiz to begin.

---

## 🕹️ How to Play

- The quiz starts **automatically** when all players have connected.  
- Each round includes **10 questions** (A, B, C, D options).  
- Players have **10 seconds** to answer each question.  
- Type the **option letter** (A/B/C/D) and press **Enter**.  
- Instant feedback after every question: ✅ *Correct!* or ❌ *Incorrect!*  
- After 10 questions:  
  - Round Leaderboard  
  - Cumulative Leaderboard  
- After a **15-second pause**, the next challenge begins automatically.

---

## 🧠 Example Question Format

```json
{
  "question": "Which of the following is the largest planet in our Solar System?",
  "options": ["Earth", "Jupiter", "Mars", "Saturn"],
  "answer": "B"
}
```

---

## 🧩 Customization

- Add or edit questions in `questions.json`.  
- Modify quiz parameters in `server.py`:  
python
  MAX_PLAYERS = 4
  QUESTIONS_PER_ROUND = 10
  TIME_LIMIT = 10
  ```
- You can also adjust waiting time between rounds or display intervals.

---

## 🏁 Example Terminal Output

### Server:
```
[SERVER STARTED] Listening on 192.168.1.50:65432
[NEW CONNECTION] Player1 connected
[NEW CONNECTION] Player2 connected
[ROUND STARTED] Sending 10 random questions
...
[ROUND RESULTS]
Player1: 8 points
Player2: 5 points

[CUMULATIVE LEADERBOARD]
Player1: 15 total
Player2: 9 total
```

### Client:
```
[CONNECTED TO SERVER]
Question 1: Which planet is known as the Red Planet?
A) Earth
B) Mars
C) Jupiter
D) Venus
> b
✅ Correct!

Round Score: 8
Cumulative Score: 15
