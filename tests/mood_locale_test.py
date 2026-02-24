import multiprocessing
import os
import socket
import sys
import time
import unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import mood.server  # noqa: E402


def send_recv(message, socket):
    socket.sendall(message.encode())
    time.sleep(0.1)
    return socket.recv(8192).decode().strip()


class MoodTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.maxDiff = None
        cls.proc = multiprocessing.Process(target=mood.server.run_server)
        cls.proc.start()
        time.sleep(0.1)
        host, port = "localhost", 1337
        cls.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        cls.socket.connect((host, port))
        send_recv('test\n', cls.socket)
        send_recv('movemonsters off\n', cls.socket)
        send_recv('locale ru_RU.UTF-8\n', cls.socket)

    def test_1_addmon(self):
        resp = send_recv("addmon dragon 1 1 'Hi hi!' 100\n", self.socket)
        test_resp = "test добавил монстра dragon с 100 очками здоровья на (1, 1), говорящего 'Hi hi!'"
        self.assertEqual(resp, test_resp)

    def test_2_move_encounter(self):
        resp = send_recv("move 0 1\n", self.socket)
        test_resp = "Перемещение в (0, 1)"
        self.assertEqual(resp, test_resp)
        resp = send_recv("move 1 0\n", self.socket)
        test_resp = r"""Перемещение в (1, 1)

 ________ 
< Hi hi! >
 -------- 
      \                    / \  //\
       \    |\___/|      /   \//  \\
            /0  0  \__  /    //  | \ \    
           /     /  \/_/    //   |  \  \  
           @_^_@'/   \/_   //    |   \   \ 
           //_^_/     \/_ //     |    \    \
        ( //) |        \///      |     \     \
      ( / /) _|_ /   )  //       |      \     _\
    ( // /) '/,_ _ _/  ( ; -.    |    _ _\.-~        .-~~~^-.
  (( / / )) ,-{        _      `-.|.-~-.           .~         `.
 (( // / ))  '/\      /                 ~-. _ .-~      .-~^-.  \
 (( /// ))      `.   {            }                   /      \  \
  (( / ))     .----~-.\        \-'                 .~         \  `. \^-.
             ///.----..>        \             _ -~             `.  ^-`  ^-_
               ///-._ _ _ _ _ _ _}^ - - - - ~                     ~-- ,.-~
                                                                  /.-~
""".strip()
        self.assertEqual(resp, test_resp)

    def test_3_attack(self):
        resp = send_recv("attack dragon axe\n", self.socket)
        test_resp = "test выхватил топор и атаковал dragon, "\
                    "нанеся 20 единиц урона\n\ndragon сейчас имеет 80 очков здоровья"
        self.assertEqual(resp, test_resp)

    @classmethod
    def tearDownClass(cls):
        cls.socket.close()
        cls.proc.terminate()
