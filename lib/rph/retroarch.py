def _extract_append_config(args):
    for index, arg in enumerate(args):
        if arg == "--appendconfig":
            if (index + 1) < len(args):
                return (args[0:index], args[index + 1], args[index + 2 :])
            # malformed, treat as missing entirely
            return (args[0:index], None, [])
        elif arg.startswith("--appendconfig="):
            return (
                args[0:index],
                arg.removeprefix("--appendconfig="),
                args[index + 1 :],
            )

    return args, None, None


def append_config(args, new_config):
    ret, config_path, remaining = _extract_append_config(args)

    if config_path:
        # we have an appendconfig flag
        ret.extend(["--appendconfig", f"{config_path}|{new_config}", *remaining])
    else:
        ret.extend(["--appendconfig", new_config])
        if remaining:
            ret.extend(remaining)

    return ret
