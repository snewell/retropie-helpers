import os.path
import unittest
from unittest.mock import patch, mock_open

from rph.tools import xdelta_patcher

import test_tools


class TestXdeltaPatche(unittest.TestCase):
    def test_no_patch(self):
        with patch("os.path.exists", return_value=False):
            test_tools.execute_in_place(
                self, xdelta_patcher.run, rom="game.iso", work_dir="/tmp", args=[]
            )

    def test_patched(self):
        game_name = "game.iso"
        game_path = None
        game_patched = False
        called_next_command = False
        called_cleanup = False

        def _makedirs(path, **kwargs):
            nonlocal game_path
            game_path = path

        def _patch(arsg, **kwargs):
            nonlocal game_patched
            game_patched = True

        def _execute(args, **kwargs):
            nonlocal called_next_command
            called_next_command = True
            self.assertEqual(args[0], os.path.join(game_path, game_name))

        def _rmtree(arg):
            nonlocal called_cleanup
            called_cleanup = True
            self.assertEqual(arg, game_path)

        with patch("os.path.exists", return_value=True), patch(
            "os.makedirs", side_effect=_makedirs
        ), patch("subprocess.run", side_effect=_patch), patch(
            "shutil.rmtree", side_effect=_rmtree
        ):
            xdelta_patcher.run(
                rom=game_name, work_dir="/tmp", args=[], execute_fn=_execute
            )

        self.assertTrue(game_patched)
        self.assertTrue(called_next_command)
        self.assertTrue(called_cleanup)
