import os
import os.path
import subprocess


def _mount(game_file, mount_dir):
    subprocess.run(
        [
            "fuseiso",
            "-p",  # create/remove mount point automatically
            game_file,
            mount_dir,
        ],
        check=True,
    )


def _unmount(mount_dir):
    subprocess.run(
        [
            "fusermount",
            "-u",
            mount_dir,
        ],
        check=True,
    )


def execute(game_file, work_dir, exec_fn):
    if os.path.isfile(game_file):
        # we have a disc image
        work_dir = os.path.join(work_dir, str(os.getpid()))
        _mount(game_file, work_dir)
        try:
            return exec_fn(work_dir)
        finally:
            _unmount(work_dir)
    elif os.path.isdir(game_file):
        # it's a directory--no work, just pass the path
        return exec_fn(game_file)
    elif os.path.islink(game_file):
        # it's a link, so recurse
        target = os.readlink(game_file)
        if not os.path.isabs(target):
            # Reconstruct the true absolute destination relative to the link's home folder
            target = os.path.normpath(os.path.join(os.path.dirname(target), target))

        return execute(os.readlink(target), work_dir, exec_fn)

    raise RuntimeError("Unexpected type of file")
