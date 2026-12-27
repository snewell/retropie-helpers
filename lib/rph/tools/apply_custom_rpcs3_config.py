import os
import os.path

import rph.cli
import rph.rpcs3

_GLOBAL_CONFIG_FILE = "config.yml"


def _make_game_custom_config_filename(config_dir, titleid):
    return os.path.join(config_dir, "custom_configs", f"config_{titleid}.yml")


def execute(*, rom, config_dir, game_config_dir, args, executor_fn=rph.cli.run_command):
    sfo_path = os.path.join(rom, "PS3_GAME", "PARAM.SFO")
    titleid = rph.rpcs3.get_title_id(sfo_path)
    game_config_file_name = _make_game_custom_config_filename(config_dir, titleid)
    if os.path.exists(game_config_file_name):
        # custom config path already exists; don't override, just launch the emulator
        executor_fn(args, needs_cleanup=False)
    override_path = os.path.join(game_config_dir, f"{titleid}.yml")
    if not os.path.exists(override_path):
        # no override files, just execute the emulator
        executor_fn(args, needs_cleanup=False)
        # TODO: look for a new file; that means the user created one and we want to make a snippet config
    # make override
    config_overrides = rph.rpcs3.parse_overrides(override_path)
    game_config = rph.rpcs3.apply_overrides(
        os.path.join(config_dir, _GLOBAL_CONFIG_FILE), config_overrides
    )
    try:
        with open(game_config_file_name, "w", encoding="utf-8") as config_file:
            config_file.write(game_config)
        # config is written, launch emulator
        executor_fn(args)
        # TODO: check for changes to the custom config; we need to update the snippet
    finally:
        if os.path.exists(game_config_file_name):
            os.remove(game_config_file_name)


if __name__ == "__main__":
    _main()
