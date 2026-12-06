import os
import os.path
import shutil

import rph.cli
import rph.files


def run(*, rom, work_dir, args, execute_fn=rph.cli.run_command):
    _, ext = os.path.splitext(rom)
    if ext != ".m3u":
        # nothing to do, so just move on
        execute_fn(args, needs_cleanup=False)
        return None
    # do work
    m3u_path = os.path.dirname(rom)

    file_list = []

    def _cb(m3u_part):
        file_list.append(os.path.join(m3u_path, m3u_part))

    rph.files.iterate_m3u_files(rom, _cb)
    if len(file_list) == 0:
        raise RuntimeError(f"{rom} has no entries")
    try:
        if len(file_list) > 1:
            # we need a workdir and to symlink
            work_dir = os.path.join(work_dir, str(os.getpid()))
            os.makedirs(work_dir, exist_ok=True)
            for i, f in enumerate(file_list):
                # TODO: handle cue/gdi
                bn = os.path.basename(f)
                tn = os.path.join(work_dir, bn)
                os.symlink(f, tn)
                file_list[i] = tn

        rph.cli.replace_or_append_arg(args, rom, file_list[0])
        execute_fn(args)
    finally:
        if os.path.exists(work_dir):
            shutil.rmtree(work_dir)
