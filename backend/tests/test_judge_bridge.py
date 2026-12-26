import socket
import time
import unittest
import zlib
from unittest.mock import Mock

from judge_bridge.attempt import Attempt
from judge_bridge.protocol import (
    HEADER, MAX_BYTES, ProtocolError, authenticate, receive_packet, send_packet,
)


class WireTests(unittest.TestCase):
    def setUp(self):
        self.reader, self.writer = socket.socketpair()
        self.addCleanup(self.reader.close)
        self.addCleanup(self.writer.close)

    def read(self):
        return receive_packet(self.reader, time.monotonic() + 1)

    def test_utf8_and_back_to_back_frames(self):
        packet = {"name": "compile-message", "log": "Số nguyên"}
        send_packet(self.writer, packet)
        send_packet(self.writer, {"name": "grading-end"})
        self.assertEqual(self.read(), packet)
        self.assertEqual(self.read(), {"name": "grading-end"})

    def test_fragmented_packet(self):
        payload = zlib.compress(b'{"name":"ping"}')
        header = HEADER.pack(len(payload))
        conn = Mock()
        conn.recv.side_effect = [header[:1], header[1:], payload[:2], payload[2:]]
        self.assertEqual(receive_packet(conn, time.monotonic() + 1), {"name": "ping"})

    def test_deadline_and_truncated_frame(self):
        with self.assertRaises(TimeoutError):
            receive_packet(self.reader, time.monotonic() - 1)
        self.writer.sendall(HEADER.pack(20) + b"half")
        self.writer.shutdown(socket.SHUT_WR)
        with self.assertRaises(EOFError):
            self.read()

    def test_bad_frames(self):
        for payload in (
            b"", b"not zlib", zlib.compress(b"[]"), zlib.compress(b"{"),
            zlib.compress(b'{"name":"ping"}') + b"extra",
            zlib.compress(b"x" * (MAX_BYTES + 1)),
        ):
            with self.subTest(length=len(payload)), self.assertRaises(ProtocolError):
                self.writer.sendall(HEADER.pack(len(payload)) + payload)
                self.read()
        self.writer.sendall(HEADER.pack(MAX_BYTES + 1))
        with self.assertRaises(ProtocolError):
            self.read()

    def test_authentication(self):
        hello = {"name": "handshake", "version": 1, "id": "worker", "key": "local"}
        authenticate(hello, "worker", "local")
        for change in ({"id": "other"}, {"key": "wrong"}, {"version": 2}, {"name": "ping"}):
            with self.subTest(change=change), self.assertRaises(ProtocolError):
                authenticate(hello | change, "worker", "local")


def event(name, **data):
    return {"name": name, "submission-id": 11, **data}


def case(position, **extra):
    return {"position": position, "status": 0, "points": 25, "total-points": 25,
            "time": 0.1, "memory": 2000} | extra


class AttemptTests(unittest.TestCase):
    def setUp(self):
        self.job = Attempt(11, (25, 25))
        self.job.accept(event("submission-acknowledged"))
        self.job.accept(event("grading-begin", pretested=False))

    def test_two_packets_and_metrics(self):
        self.job.accept(event("test-case-status", cases=[case(1, points=15, time=0.5)]))
        self.job.accept(event("test-case-status", cases=[case(2, memory=3000)]))
        self.job.accept(event("grading-end"))
        self.assertEqual(self.job.summary(), {
            "state": "D", "verdict": "PAC", "points": 40, "seconds": 0.5, "memory_kib": 3000,
        })
        with self.assertRaises(ProtocolError):
            self.job.accept(event("grading-end"))

    def test_flags_and_verdict_have_distinct_priorities(self):
        self.job.accept(event("test-case-status", cases=[
            case(1, status=4 | 1, points=0), case(2, status=2, points=0),
        ]))
        self.job.accept(event("grading-end"))
        self.assertEqual(self.job.results[0].verdict, "TLE")
        self.assertEqual(self.job.summary()["verdict"], "RTE")

    def test_bad_case_does_not_partially_accept_packet(self):
        for invalid in (case(1), case(3), case(2, points=26), case(2, status=32),
                        case(2, time=float("nan")), case(2, status=128), case(2, memory=-1)):
            with self.subTest(case=invalid), self.assertRaises(ProtocolError):
                self.job.accept(event("test-case-status", cases=[case(1), invalid]))
            self.assertEqual(self.job.results, [])

    def test_reject_stale_or_out_of_order_events(self):
        late = event("test-case-status", cases=[case(1)]) | {"submission-id": 10}
        for packet in (late, event("grading-end"), event("compile-error"), event("submission-acknowledged")):
            with self.subTest(packet=packet), self.assertRaises(ProtocolError):
                self.job.accept(packet)
        self.assertEqual(self.job.results, [])
        with self.assertRaises(ProtocolError):
            self.job.summary()

    def test_lost_connection_revokes_attempt(self):
        self.job.accept(event("test-case-status", cases=[case(1)]))
        self.job.retire()
        with self.assertRaises(ProtocolError):
            self.job.accept(event("test-case-status", cases=[case(2)]))
        with self.assertRaises(ProtocolError):
            self.job.summary()

    def test_internal_error_discards_partial_credit(self):
        self.job.accept(event("test-case-status", cases=[case(1)]))
        self.job.accept(event("internal-error"))
        self.assertEqual(self.job.summary(), {"state": "IE", "verdict": "IE", "points": None})
