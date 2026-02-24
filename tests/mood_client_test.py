import io
import os
import sys
import unittest
from unittest.mock import MagicMock, patch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import mood.client  # noqa: E402


class MoodTest(unittest.TestCase):

    def test_1_addmon(self):
        tests = [
                "addmon dragon hello 'Hi hi!' coords 1 1 hp 100",
                "addmon jgsbat coords 5 2 hello Hello hp 10",
                "addmon kiss coords 100 100 hello Hello hp 10"
                ]
        ans1 = "addmon dragon 1 1 'Hi hi!' 100\n".encode()
        ans2 = "addmon jgsbat 5 2 Hello 10\n".encode()
        my_parse_args = MagicMock(
                return_value=type("Args", (), {'file': None, 'login': 'test'})
                )
        with (patch('sys.stdin', io.StringIO('\n'.join(tests))),
              patch('mood.client.parse_args', my_parse_args),
              patch('socket.socket', MagicMock()) as my_socket_cls,
              patch('sys.stdout', io.StringIO()) as stdout,
              ):
            my_socket = my_socket_cls.return_value.__enter__.return_value
            my_socket.recv.return_value = "1Succes".encode()
            mood.client.run_client()
            my_socket.sendall.assert_any_call(ans1)
            my_socket.sendall.assert_any_call(ans2)
            self.assertIn("Invalid coords", stdout.getvalue())

    def test_2_addmon(self):
        tests = [
                "left",
                "right"
                ]
        ans1 = "move -1 0\n".encode()
        ans2 = "move 1 0\n".encode()
        my_parse_args = MagicMock(
                return_value=type("Args", (), {'file': None, 'login': 'test'})
                )
        with (patch('sys.stdin', io.StringIO('\n'.join(tests))),
              patch('mood.client.parse_args', my_parse_args),
              patch('socket.socket', MagicMock()) as my_socket_cls,
              patch('sys.stdout', io.StringIO()),
              ):
            my_socket = my_socket_cls.return_value.__enter__.return_value
            my_socket.recv.return_value = "1Succes".encode()
            mood.client.run_client()
            my_socket.sendall.assert_any_call(ans1)
            my_socket.sendall.assert_any_call(ans2)
