"""
Unit tests for 21 Online Multiplayer networking layer.
Tests socket connection, room creation, join matching, and message relaying.
"""
import unittest
import time
from net.network import TwentyOneServer, TwentyOneClient

class TestNetwork(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = TwentyOneServer(host="127.0.0.1", port=9999)
        cls.server.start()
        time.sleep(0.1)

    @classmethod
    def tearDownClass(cls):
        cls.server.stop()

    def test_room_create_and_join(self):
        client1 = TwentyOneClient()
        client2 = TwentyOneClient()

        self.assertTrue(client1.connect(host="127.0.0.1", port=9999))
        self.assertTrue(client1.create_room())

        # Wait for ROOM_CREATED
        created = False
        room_code = ""
        for _ in range(20):
            msgs = client1.poll_messages()
            for m in msgs:
                if m.get("type") == "ROOM_CREATED":
                    created = True
                    room_code = m.get("code")
                    break
            if created:
                break
            time.sleep(0.05)

        self.assertTrue(created)
        self.assertEqual(len(room_code), 4)

        # Client 2 joins room
        self.assertTrue(client2.connect(host="127.0.0.1", port=9999))
        self.assertTrue(client2.join_room(room_code))

        joined = False
        for _ in range(20):
            msgs = client2.poll_messages()
            for m in msgs:
                if m.get("type") == "ROOM_JOINED":
                    joined = True
                    break
            if joined:
                break
            time.sleep(0.05)

        self.assertTrue(joined)

        # Client 1 should receive OPPONENT_JOINED
        host_notified = False
        for _ in range(20):
            msgs = client1.poll_messages()
            for m in msgs:
                if m.get("type") == "OPPONENT_JOINED":
                    host_notified = True
                    break
            if host_notified:
                break
            time.sleep(0.05)

        self.assertTrue(host_notified)

        client1.disconnect()
        client2.disconnect()

if __name__ == "__main__":
    unittest.main()
