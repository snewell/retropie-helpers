import unittest
from unittest.mock import patch, mock_open

import rph.files


class TestRphFileImitation(unittest.TestCase):
    def test_imitation_no_original(self):
        original_file = "my-save.srm"
        target_file = "real-save.srm"

        def _is_file(file_path):
            return file_path != original_file

        copied = False

        def _copy(source, destination):
            nonlocal copied
            copied = True

        with patch("os.path.isfile", side_effect=_is_file), patch(
            "shutil.copy2", side_effect=_copy
        ):
            data = [rph.files.ImitateData(original_file, target_file)]
            rph.files.imitate_files(data, lambda: 0)

        self.assertTrue(copied)
