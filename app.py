
# app.py — FastAPI blind relay for E2E chat
import base64, sqlite3
from datetime import datetime
from typing import Set
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

DB = "messages.db"

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

# def setup_db():
#     con = sqlite3.connect(DB)
#     cur = con.cursor()
#     cur.execute("""
#       CREATE TABLE IF NOT EXISTS messages(
#         id INTEGER PRIMARY KEY,
#         room TEXT,
#         user_id BLOB,
#         message BLOB,
#         iv BLOB,
#         tag BLOB,
#         timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
#       )
#     """)
#     con.commit(); con.close()

# def store_row(room: str, enc_username: bytes, enc_message: bytes, iv: bytes, tag: bytes):
#     con = sqlite3.connect(DB)
#     cur = con.cursor()
#     cur.execute("INSERT INTO messages(room,user_id,message,iv,tag,timestamp) VALUES (?,?,?,?,?,?)",
#                 (room, enc_username, enc_message, iv, tag, datetime.now()))
#     con.commit(); con.close()

def setup_db():
    import os, sqlite3
    path = os.path.abspath("messages.db")
    print("DB path:", path)
    con = sqlite3.connect(path)
    cur = con.cursor()
    cur.execute("""
      CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY,
        room TEXT,
        user_id BLOB,
        message BLOB,
        iv BLOB,
        tag BLOB,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
      )
    """)
    con.commit()
    # -- auto-migrate if table existed without new cols --
    cur.execute("PRAGMA table_info(messages)")
    cols = [row[1] for row in cur.fetchall()]
    if "room" not in cols:
        cur.execute("ALTER TABLE messages ADD COLUMN room TEXT"); con.commit()
    if "tag" not in cols:
        cur.execute("ALTER TABLE messages ADD COLUMN tag  BLOB"); con.commit()
    con.close()


class Hub:
    def __init__(self):
        self.active: Set[WebSocket] = set()
    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.add(ws)
    def disconnect(self, ws: WebSocket):
        self.active.discard(ws)
    async def broadcast(self, payload: dict):
        dead = []
        for ws in list(self.active):
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)

hub = Hub()
setup_db()

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await hub.connect(ws)
    try:
        while True:
            # Expect JSON: {room, iv, u, m, tag} where values except room are base64 strings
            data = await ws.receive_json()
            room = data.get("room", "general")
            # Blind relay: just store and rebroadcast as-is (server never decrypts or checks MAC)
            try:
                store_row(
                    room,
                    base64.b64decode(data["u"]),
                    base64.b64decode(data["m"]),
                    base64.b64decode(data["iv"]),
                    base64.b64decode(data["tag"]),
                )
            except Exception as e:
                # If DB schema mismatch, print and continue (dev convenience)
                print("DB store error:", e)
            # Broadcast to everyone; clients do MAC verify + decrypt locally
            await hub.broadcast(data)
    except WebSocketDisconnect:
        hub.disconnect(ws)
    except Exception as e:
        print("WS error:", e)
        hub.disconnect(ws)
