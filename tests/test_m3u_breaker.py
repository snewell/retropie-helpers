import os.path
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
        m3u_entries = ["game.iso"]
        called_next_command = False

        def _execute(args, **kwargs):
            nonlocal called_next_command
            called_next_command = True
            self.assertEqual(args[0], m3u_entries[0])

        with patch(
            "rph.files.iterate_m3u_files",
            side_effect=test_tools.mock_iterate_files(m3u_entries),
        ), patch("shutil.rmtree", return_value=None):
            m3u_breaker.run(
                rom="game.m3u", work_dir="/tmp", args=[], execute_fn=_execute
            )

    def test_multiple_m3u_entries(self):
        m3u_entries = [
            "disc1.iso",
            "disc2.iso",
        ]
        called_next_command = False

        def _execute(args, **kwargs):
            nonlocal called_next_command
            called_next_command = True
            self.assertEqual(os.path.basename(args[0]), m3u_entries[0])

        with patch(
            "rph.files.iterate_m3u_files",
            side_effect=test_tools.mock_iterate_files(m3u_entries),
        ), patch("os.makedirs", return_value=None), patch(
            "os.symlink", return_value=None
        ), patch(
            "shutil.rmtree", return_value=None
        ):
            m3u_breaker.run(
                rom="game.m3u", work_dir="/tmp", args=[], execute_fn=_execute
            )

    def test_m3u_filelist(self):
        rom = "game.m3u"
        m3u_entries = [
            "disc1.iso",
            "disc2.iso",
        ]
        with patch(
            "rph.files.iterate_m3u_files",
            side_effect=test_tools.mock_iterate_files(m3u_entries),
        ):
            files = m3u_breaker._build_file_list(rom)
            self.assertEqual(m3u_entries, files)

    def test_m3u_with_nested_tracks(self):
        rom = "game.m3u"
        m3u_entries = [
            "disc1.cue",
            "disc2.gdi",
        ]
        cue_entries = [
            "Track 1.bin",
        ]
        gdi_entries = [
            "track1.bin",
            "track2.raw",
            "track3.bin",
        ]
        expected = [
            *cue_entries,
            "disc1.cue",
            *gdi_entries,
            "disc2.gdi",
        ]

        def _mock_open(filename, *args, **kwargs):
            if filename == "disc1.cue":
                return mock_open(read_data=test_tools.build_cue_data(cue_entries))()
            elif filename == "disc2.gdi":
                return mock_open(read_data=test_tools.build_gdi_data(gdi_entries))()
            return None

        with patch(
            "rph.files.iterate_m3u_files",
            side_effect=test_tools.mock_iterate_files(m3u_entries),
        ), patch("builtins.open", side_effect=_mock_open):
            files = m3u_breaker._build_file_list(rom)
            self.assertEqual(expected, files)
