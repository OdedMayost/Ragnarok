# Ragnarök

A Wii-style game console with no console hardware: **your Android phone is the controller and your PC is the screen**. Players sign in from the phone, pick a game, and play online against another Ragnarök player, using the phone's **accelerometer** or on-screen buttons.

It is built as a three-tier system: an **Android app (Java)**, a **PC game client (Python, pygame)** and a central **game server (Python, SQLite)**, connected by a custom TCP protocol with **Diffie-Hellman key exchange and AES encryption**. Demonstrated with **25 players playing at the same time**.

12th-grade Computer Science (Cyber) final project · Herzog High School, Kfar Saba · 2021–2022

| Bowling | Rock Hero |
|---|---|
| ![Bowling](docs/bowling.png) | ![Rock Hero](docs/rock-hero.png) |

## Games

- **Bowling:** 10 frames, two players take turns. Hold the button on the phone, swing the phone and release: the accelerometer reading sets the throw's strength and direction.
- **Rock Hero:** arrows fall to a song; hit the matching arrow button on the phone when the arrow reaches the bottom. Missing costs a heart, the last player with hearts wins.

## Architecture

![Architecture](docs/architecture.png)

```mermaid
flowchart LR
    P1[Android phone<br/>controller app] -- TCP 50000 --> C1[PC game client<br/>Python + pygame]
    P2[Android phone<br/>controller app] -- TCP 50000 --> C2[PC game client<br/>Python + pygame]
    C1 -- TCP 55555 --> S[Super Server<br/>Python, thread per client]
    C2 -- TCP 55555 --> S
    S --- DB[(SQLite<br/>Users, Computers)]
    P1 -. sign-in, key exchange .-> S
```

| Component | Folder | What it does |
|---|---|---|
| **Android controller** | `RagnarokApp/` (Java) | Intro video, connect to a PC by its computer ID, sign up / sign in, game menu, and the controller screens for each game (accelerometer for bowling, arrow buttons for Rock Hero) |
| **PC game client** | `RagnarokPython/` (Python) | Shows the menus and the game. It is a TCP server for the phone and a client of the Super Server. Separate threads handle the phone, the Super Server and the game loop, sharing message queues protected by locks |
| **Super Server** | `SuperServerRagnarok/` (Python) | A thread per connected client, matchmaking between two players of the same game, game results, and user/computer records in SQLite |

## Protocol and security

- All messages go over TCP with a length prefix (`tcp_by_size.py`), so messages of any size arrive whole.
- Each message is a 5-letter code plus `~`-separated fields, for example `SGNIN~user~password`, `TYGAM~1` (choose a game), `ACLRT~18.3~65` (bowling throw: acceleration and direction), `PINUM~8` (pins knocked down), `PRESS~2` (arrow pressed), `ENDED` (game over).
- **Diffie-Hellman key exchange** between the phone and the Super Server creates a shared key without sending it over the network.
- Passwords are **AES-encrypted** in transit with that key and stored as **SHA-256 hashes**.
- Database queries use parameters, which prevents SQL injection.

## Run it

The PC client and the server were built and tested on **Windows**.

1. `pip install -r requirements.txt`
2. Start the Super Server: `cd SuperServerRagnarok` → `python SuperServer.py` (it creates an empty `database.db` on first run).
3. Set the Super Server's IP address in `RagnarokPython/Server.py` (`ip_super_server`) and in `RagnarokApp/.../StartupActivity.java`.
4. Optional: put a few `.mp3` files in `RagnarokPython/Music/` for Rock Hero. The original songs are not included because they are copyrighted.
5. Start the PC client: `cd RagnarokPython` → `python Server.py`. It shows its computer ID.
6. Open `RagnarokApp/` in Android Studio, install the app on an Android phone (Android 5.0+), enter the computer ID and sign in.
