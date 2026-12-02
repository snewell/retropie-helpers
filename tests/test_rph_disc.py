import unittest
from unittest.mock import mock_open, patch

import rph.disc


class TestRphDisc(unittest.TestCase):
    def test_detect_file(self):
        mount_call = 0
        umount_call = 0

        def _run_mount(command, **kwargs):
            if command[0] == "fuseiso":
                nonlocal mount_call
                mount_call += 1
            elif command[0] == "fusermount":
                nonlocal umount_call
                umount_call += 1

        executed = False

        def _execute_game(work_dir):
            nonlocal executed
            executed = True

        with patch("os.path.isfile", return_value=True), patch(
            "subprocess.run", side_effect=_run_mount
        ):
            rph.disc.execute("game.iso", "/tmp", _execute_game)

        self.assertEqual(mount_call, 1)
        self.assertEqual(umount_call, 1)
        self.assertTrue(executed)

    def test_detect_dir(self):
        game_file = "game.iso"
        executed = False

        def _execute_game(work_dir):
            self.assertEqual(work_dir, game_file)
            nonlocal executed
            executed = True

        with patch("os.path.isfile", return_value=False), patch(
            "os.path.isdir", return_value=True
        ), patch("subprocess.run", side_effect=RuntimeError("shouldn't try to mount")):
            rph.disc.execute(game_file, "/tmp", _execute_game)

        self.assertTrue(executed)

    def test_detect_link(self):
        game_file = "game.iso"
        real_file = "real_game.iso"
        executed = False

        def _execute_game(work_dir):
            self.assertEqual(work_dir, real_file)
            nonlocal executed
            executed = True

        with patch("os.path.isfile", return_value=False), patch(
            "os.path.isdir", side_effect=lambda x: x == real_file
        ), patch("os.path.islink", return_value=True), patch(
            "os.readlink", return_value=real_file
        ), patch(
            "subprocess.run", side_effect=RuntimeError("shouldn't try to mount")
        ):
            rph.disc.execute(game_file, "/tmp", _execute_game)

        self.assertTrue(executed)


if __name__ == "__main__":
    unittest.main()
