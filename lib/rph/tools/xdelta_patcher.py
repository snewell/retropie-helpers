import os
import os.path
import shutil
import subprocess

import rph.cli
import rph.patch


def _make_xdelta_patcher(work_dir):
    def _do_xdelta(original):
        base = os.path.basename(original)
        romdir = os.path.dirname(original)
        out_file = os.path.join(work_dir, base)
        no_ext, _ = os.path.splitext(base)
        patch = os.path.join(f"{romdir}", f"{no_ext}.xdelta")
        subprocess.run(
            [
                "xdelta3",
                "-d",
                "-s",
                original,
                patch,
                out_file,
            ],
            check=True,
        )

    return _do_xdelta


def run(*, rom, work_dir, args, execute_fn=rph.cli.run_command):
    work_dir = os.path.join(work_dir, str(os.getpid()))
    pi = rph.patch.build_patch_info(rom, "xdelta")
    if not pi.files_to_patch:
        execute_fn(args, needs_cleanup=False)
        return None
    try:
        os.makedirs(work_dir, exist_ok=True)
        rph.patch.do_patch_work(pi, work_dir, _make_xdelta_patcher(work_dir))
        target = os.path.join(work_dir, os.path.basename(rom))
        rph.cli.replace_or_append_arg(args, rom, target)

        # everything is patched, execute
        execute_fn(args)

    finally:
        if os.path.exists(work_dir):
            shutil.rmtree(work_dir)
