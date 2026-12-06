import unittest
from unittest.mock import patch, mock_open

from rph.tools import m3u_breaker

import test_tools


class TestM3uBreaker(unittest.TestCase):
    def test_non_m3u(self):
        test_tools.execute_in_place(
            self, m3u_breaker.run, rom="game.iso", work_dir="/tmp", args=[]
        )

    def test_empty_m3u(self):
        m3u_data = ""
        with self.assertRaises(RuntimeError):
            with patch("builtins.open", mock_open(read_data=m3u_data)):
                m3u_breaker.run(rom="game.m3u", work_dir="/tmp", args=[])

    def test_single_m3u(self):
        m3u_data = "game.iso"
        called_next_command = False

        def _execute(args, **kwargs):
            nonlocal called_next_command
            called_next_command = True
            self.assertEqual(args[0], m3u_data)

        with patch("builtins.open", mock_open(read_data=m3u_data)), patch(
            "shutil.rmtree", return_value=None
        ):
            m3u_breaker.run(
                rom="game.m3u", work_dir="/tmp", args=[], execute_fn=_execute
            )
