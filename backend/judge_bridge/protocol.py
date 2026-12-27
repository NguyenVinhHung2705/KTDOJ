"""Framing and authentication for the VNOI judge v1 probe."""

import json
import secrets
import socket
import struct
import time
import zlib

HEADER = struct.Struct("!I")
MAX_BYTES = 1 << 20  # Local probe limit, both before and after inflation.


class ProtocolError(ValueError):
    pass


def send_packet(conn: socket.socket, packet: dict) -> None:
    data = json.dumps(packet, allow_nan=False).encode("utf-8")
    payload = zlib.compress(data)
    if max(len(data), len(payload)) > MAX_BYTES:
        raise ProtocolError("Packet too large")
    conn.sendall(HEADER.pack(len(payload)) + payload)


def _read_exact(conn: socket.socket, size: int, deadline: float) -> bytes:
    data = bytearray()
    while len(data) < size:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Judge packet deadline expired")
        conn.settimeout(remaining)
        chunk = conn.recv(size - len(data))
        if not chunk:
            raise EOFError("Judge connection closed before packet was complete")
        data.extend(chunk)
    return bytes(data)


def receive_packet(conn: socket.socket, deadline: float, *, limit=MAX_BYTES) -> dict:
    (size,) = HEADER.unpack(_read_exact(conn, HEADER.size, deadline))
    if not 0 < size <= limit:
        raise ProtocolError("Invalid packet length")
    payload = _read_exact(conn, size, deadline)
    decoder = zlib.decompressobj()
    try:
        raw = decoder.decompress(payload, limit + 1)
        if len(raw) > limit or not decoder.eof or decoder.unused_data:
            raise ProtocolError("Invalid compressed frame")
        packet = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError, zlib.error, RecursionError) as exc:
        raise ProtocolError("Invalid packet encoding") from exc
    if not isinstance(packet, dict) or not isinstance(packet.get("name"), str):
        raise ProtocolError("Missing packet name")
    return packet


def authenticate(packet: dict, judge_id: str, key: str) -> None:
    supplied = packet.get("key")
    if (
        packet.get("name") != "handshake"
        or type(packet.get("version")) is not int
        or packet["version"] != 1
        or packet.get("id") != judge_id
        or not key
        or not isinstance(supplied, str)
        or not supplied.isascii()
        or not secrets.compare_digest(supplied, key)
    ):
        raise ProtocolError("Judge authentication failed")
