"""
Lightweight TCP Networking Layer for 21 Online Multiplayer.
Provides Room-Code matching (Host/Join), thread-safe client messaging, and dedicated server execution.
"""
import socket
import threading
import json
import random
import string
import time
import queue
from typing import Dict, Optional, Tuple, Any

DEFAULT_PORT = 8888

def generate_room_code(length: int = 4) -> str:
    """Generates a uppercase 4-letter room code (e.g. 'A7X9')."""
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

class TwentyOneServer:
    def __init__(self, host: str = "0.0.0.0", port: int = DEFAULT_PORT) -> None:
        self.host = host
        self.port = port
        self.server_socket: Optional[socket.socket] = None
        self.running: bool = False
        self.rooms: Dict[str, Dict[str, Any]] = {} # code -> {host_conn, client_conn, seed, lock}
        self.lock = threading.Lock()

    def start(self) -> None:
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(10)
        self.running = True
        print(f"[SERVER] 21 Multiplayer Server running on {self.host}:{self.port}")

        threading.Thread(target=self._accept_connections, daemon=True).start()

    def _accept_connections(self) -> None:
        while self.running:
            try:
                conn, addr = self.server_socket.accept()
                threading.Thread(target=self._handle_client, args=(conn, addr), daemon=True).start()
            except Exception:
                break

    def _send_json(self, conn: socket.socket, data: Dict[str, Any]) -> bool:
        try:
            msg = json.dumps(data) + "\n"
            conn.sendall(msg.encode('utf-8'))
            return True
        except Exception:
            return False

    def _handle_client(self, conn: socket.socket, addr: Tuple[str, int]) -> None:
        client_room_code: Optional[str] = None
        role: Optional[str] = None

        buffer = ""
        while self.running:
            try:
                data = conn.recv(4096).decode('utf-8')
                if not data:
                    break
                buffer += data
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    if not line.strip():
                        continue
                    msg = json.loads(line)
                    cmd = msg.get("cmd")

                    if cmd == "CREATE_ROOM":
                        with self.lock:
                            code = generate_room_code()
                            while code in self.rooms:
                                code = generate_room_code()
                            seed = random.randint(100000, 999999)
                            self.rooms[code] = {
                                "host": conn,
                                "client": None,
                                "seed": seed,
                                "code": code
                            }
                            client_room_code = code
                            role = "HOST"
                        self._send_json(conn, {
                            "type": "ROOM_CREATED",
                            "code": code,
                            "seed": seed,
                            "role": "HOST"
                        })

                    elif cmd == "JOIN_ROOM":
                        code = msg.get("code", "").upper()
                        with self.lock:
                            room = self.rooms.get(code)
                            if not room:
                                self._send_json(conn, {"type": "ERROR", "msg": f"Room '{code}' not found."})
                            elif room["client"] is not None:
                                self._send_json(conn, {"type": "ERROR", "msg": f"Room '{code}' is full."})
                            else:
                                room["client"] = conn
                                client_room_code = code
                                role = "CLIENT"
                                host_conn = room["host"]
                                seed = room["seed"]

                        if client_room_code:
                            # Notify joiner
                            self._send_json(conn, {
                                "type": "ROOM_JOINED",
                                "code": code,
                                "seed": seed,
                                "role": "CLIENT"
                            })
                            # Notify host that opponent joined
                            self._send_json(host_conn, {
                                "type": "OPPONENT_JOINED",
                                "code": code
                            })

                    elif cmd == "ACTION":
                        if client_room_code and role:
                            with self.lock:
                                room = self.rooms.get(client_room_code)
                            if room:
                                target_conn = room["client"] if role == "HOST" else room["host"]
                                if target_conn:
                                    self._send_json(target_conn, {
                                        "type": "ACTION",
                                        "action": msg.get("action"),
                                        "data": msg.get("data", {}),
                                        "sender": role
                                    })
            except Exception:
                break

        # Handle disconnect
        if client_room_code:
            with self.lock:
                room = self.rooms.get(client_room_code)
                if room:
                    other_conn = room["client"] if role == "HOST" else room["host"]
                    if other_conn:
                        self._send_json(other_conn, {"type": "ROOM_EMPTY", "reason": "OPPONENT_DISCONNECTED"})
                    del self.rooms[client_room_code]

        try:
            conn.close()
        except Exception:
            pass

    def stop(self) -> None:
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except Exception:
                pass


class TwentyOneClient:
    def __init__(self) -> None:
        self.socket: Optional[socket.socket] = None
        self.connected: bool = False
        self.room_code: Optional[str] = None
        self.role: Optional[str] = None # "HOST" or "CLIENT"
        self.seed: Optional[int] = None
        self.msg_queue: queue.Queue = queue.Queue()
        self.running: bool = False

    def connect(self, host: str = "127.0.0.1", port: int = DEFAULT_PORT) -> bool:
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((host, port))
            self.connected = True
            self.running = True
            threading.Thread(target=self._receive_loop, daemon=True).start()
            return True
        except Exception as e:
            self.connected = False
            return False

    def _send_cmd(self, cmd: str, extra: Optional[Dict[str, Any]] = None) -> bool:
        if not self.connected or not self.socket:
            return False
        try:
            data = {"cmd": cmd}
            if extra:
                data.update(extra)
            msg = json.dumps(data) + "\n"
            self.socket.sendall(msg.encode('utf-8'))
            return True
        except Exception:
            return False

    def create_room(self) -> bool:
        return self._send_cmd("CREATE_ROOM")

    def join_room(self, code: str) -> bool:
        return self._send_cmd("JOIN_ROOM", {"code": code.upper()})

    def send_action(self, action: str, data: Optional[Dict[str, Any]] = None) -> bool:
        return self._send_cmd("ACTION", {"action": action, "data": data or {}})

    def _receive_loop(self) -> None:
        buffer = ""
        while self.running and self.connected and self.socket:
            try:
                chunk = self.socket.recv(4096).decode('utf-8')
                if not chunk:
                    break
                buffer += chunk
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    if not line.strip():
                        continue
                    msg = json.loads(line)
                    m_type = msg.get("type")
                    if m_type == "ROOM_CREATED":
                        self.room_code = msg.get("code")
                        self.role = "HOST"
                        self.seed = msg.get("seed")
                    elif m_type == "ROOM_JOINED":
                        self.room_code = msg.get("code")
                        self.role = "CLIENT"
                        self.seed = msg.get("seed")

                    self.msg_queue.put(msg)
            except Exception:
                break

        self.connected = False
        self.msg_queue.put({"type": "DISCONNECTED"})

    def poll_messages(self) -> list:
        msgs = []
        while not self.msg_queue.empty():
            try:
                msgs.append(self.msg_queue.get_nowait())
            except queue.Empty:
                break
        return msgs

    def disconnect(self) -> None:
        self.running = False
        self.connected = False
        if self.socket:
            try:
                self.socket.close()
            except Exception:
                pass
