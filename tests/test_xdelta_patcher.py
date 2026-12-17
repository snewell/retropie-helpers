import os.path
import unittest
from unittest.mock import patch, mock_open

from rph.tools import xdelta_patcher

import test_tools


class TestXdeltaPatcher(unittest.TestCase):
    def test_no_patch(self):
        with test_tools.make_path_exists_patch(self, []):
            test_tools.execute_in_place(
                self, xdelta_patcher.run, rom="game.iso", work_dir="/tmp", args=[]
            )

    def test_patched(self):
        game_name = "game.iso"
        game_patch = "game.xdelta"
        game_path = None
        game_patched = False
        called_next_command = False
        called_cleanup = False

        files_that_exist = [
            game_name,
            game_patch,
        ]

        def _makedirs(path, **kwargs):
            nonlocal game_path
            game_path = path
            files_that_exist.append(game_path)

        def _patch(arsg):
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

        with test_tools.make_path_exists_patch(self, files_that_exist), patch(
            "os.makedirs", side_effect=_makedirs
        ), patch("rph.tools.xdelta_patcher._do_xdelta", side_effect=_patch), patch(
            "shutil.rmtree", side_effect=_rmtree
        ):
            xdelta_patcher.run(
                rom=game_name, work_dir="/tmp", args=[], execute_fn=_execute
            )

        self.assertTrue(game_patched)
        self.assertTrue(called_next_command)
        self.assertTrue(called_cleanup)

    def test_patch_iso_place(self):
        game_name = "game.iso"
        game_patch = "game.xdelta"

        game_patched = False
        called_next_command = False

        def _patch(arsg):
            nonlocal game_patched
            game_patched = True

        def _execute(args, **kwargs):
            nonlocal called_next_command
            called_next_command = True
            self.assertEqual(args, [])

        with test_tools.make_path_exists_patch(self, [game_name, game_patch]), patch(
            "rph.tools.xdelta_patcher._do_xdelta", side_effect=_patch
        ), patch("rph.tools.xdelta_patcher._need_to_patch", return_value=False), patch(
            "shutil.copy2", return_value=None
        ), patch(
            "os.replace", return_value=None
        ):
            xdelta_patcher.run_in_place(
                rom=game_name,
                args=[],
                execute_fn=_execute,
            )

        self.assertTrue(game_patched)
        self.assertTrue(called_next_command)

    def test_up_to_date(self):
        current_rom = "game.iso"
        patch_file = "game.xdelta"
        original = f"{current_rom}.original"

        times = {
            current_rom: 1,
            patch_file: 0,
            original: 0,
        }

        with test_tools.make_get_mtime_patch(self, times):
            self.assertFalse(
                xdelta_patcher._need_to_patch(original, patch_file, current_rom)
            )

    def test_newer_base_game(self):
        current_rom = "game.iso"
        patch_file = "game.xdelta"
        original = f"{current_rom}.original"

        times = {
            current_rom: 1,
            patch_file: 0,  # patch is older
            original: 2,  # original is newer
        }

        with test_tools.make_get_mtime_patch(self, times):
            self.assertTrue(
                xdelta_patcher._need_to_patch(original, patch_file, current_rom)
            )

    def test_newer_patch(self):
        current_rom = "game.iso"
        patch_file = "game.xdelta"
        original = f"{current_rom}.original"

        times = {
            current_rom: 1,
            patch_file: 2,  # patch is newer
            original: 0,  # original is older
        }

        with test_tools.make_get_mtime_patch(self, times):
            self.assertTrue(
                xdelta_patcher._need_to_patch(original, patch_file, current_rom)
            )
