import unittest

import rph_retroarch


class TestRetroarchLib(unittest.TestCase):
    def test_find_no_append_config(self):
        original_args = ["--config", "retroarch.cfg"]
        new_config = "my-config.cfg"
        expected_append = ["--appendconfig", new_config]
        expected_args = original_args + expected_append
        actual_args = rph_retroarch.append_config(original_args, new_config)
        self.assertEqual(actual_args, expected_args)

    def test_append_config_end(self):
        first_config = "my-config.cfg"
        second_config = "another-config.cfg"
        common_args = ["--config", "retroarch.cfg", "--appendconfig"]
        original_args = common_args + [first_config]
        expected_args = common_args + [f"{first_config}|{second_config}"]
        actual_args = rph_retroarch.append_config(original_args, second_config)
        self.assertEqual(actual_args, expected_args)

    def test_append_config_end_equals(self):
        first_config = "my-config.cfg"
        second_config = "another-config.cfg"
        common_args = ["--config", "retroarch.cfg"]
        original_args = common_args + [f"--appendconfig={first_config}"]
        expected_args = common_args + [
            "--appendconfig",
            f"{first_config}|{second_config}",
        ]
        actual_args = rph_retroarch.append_config(original_args, second_config)
        self.assertEqual(actual_args, expected_args)

    def test_append_config_beg(self):
        first_config = "my-config.cfg"
        second_config = "another-config.cfg"
        trailing_args = ["--config", "retroarch.cfg"]
        original_args = ["--appendconfig", first_config] + trailing_args
        expected_args = [
            "--appendconfig",
            f"{first_config}|{second_config}",
        ] + trailing_args
        actual_args = rph_retroarch.append_config(original_args, second_config)
        self.assertEqual(actual_args, expected_args)

    def test_append_config_beg_equals(self):
        first_config = "my-config.cfg"
        second_config = "another-config.cfg"
        trailing_args = ["--config", "retroarch.cfg"]
        original_args = [f"--appendconfig={first_config}"] + trailing_args
        expected_args = [
            "--appendconfig",
            f"{first_config}|{second_config}",
        ] + trailing_args
        actual_args = rph_retroarch.append_config(original_args, second_config)
        self.assertEqual(actual_args, expected_args)

    def test_append_config_mid(self):
        first_config = "my-config.cfg"
        second_config = "another-config.cfg"
        leading_args = ["--config", "retroarch.cfg", "--appendconfig"]
        trailing_args = ["--another-arg"]
        original_args = leading_args + [first_config] + trailing_args
        expected_args = (
            leading_args + [f"{first_config}|{second_config}"] + trailing_args
        )
        actual_args = rph_retroarch.append_config(original_args, second_config)
        self.assertEqual(actual_args, expected_args)

    def test_append_config_mid_equals(self):
        first_config = "my-config.cfg"
        second_config = "another-config.cfg"
        leading_args = ["--config", "retroarch.cfg"]
        trailing_args = ["--another-arg"]
        original_args = (
            leading_args + [f"--appendconfig={first_config}"] + trailing_args
        )
        expected_args = (
            leading_args
            + ["--appendconfig", f"{first_config}|{second_config}"]
            + trailing_args
        )
        actual_args = rph_retroarch.append_config(original_args, second_config)
        self.assertEqual(actual_args, expected_args)

    def test_find_missing_append_config(self):
        original_args = ["--config", "retroarch.cfg", "--appendconfig"]
        new_config = "my-config.cfg"
        expected_args = original_args + [new_config]
        actual_args = rph_retroarch.append_config(original_args, new_config)
        self.assertEqual(actual_args, expected_args)

    def test_find_missing_append_config_equals(self):
        leading_args = ["--config", "retroarch.cfg"]
        original_args = leading_args + ["--appendconfig="]
        new_config = "my-config.cfg"
        expected_args = leading_args + ["--appendconfig", new_config]
        actual_args = rph_retroarch.append_config(original_args, new_config)
        self.assertEqual(actual_args, expected_args)

    def test_append_config_mid_equals_missing(self):
        second_config = "another-config.cfg"
        leading_args = ["--config", "retroarch.cfg"]
        trailing_args = ["--another-arg"]
        original_args = leading_args + ["--appendconfig="] + trailing_args
        expected_args = leading_args + ["--appendconfig", second_config] + trailing_args
        actual_args = rph_retroarch.append_config(original_args, second_config)
        self.assertEqual(actual_args, expected_args)
