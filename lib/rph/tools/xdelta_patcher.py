from dataclasses import dataclass

import os
import os.path
import shutil
import subprocess

import rph.cli
import rph.patch


@dataclass
class _PatchData:
    original: str
    patch: str
    out_file: str


def _make_patch_data(original, out_file):
    romdir = os.path.dirname(original)
    no_ext, _ = os.path.splitext(original)
    patch = os.path.join(f"{romdir}", f"{no_ext}.xdelta")
    return _PatchData(original, patch, out_file)


def _do_xdelta(pd):
    subprocess.run(
        [
            "xdelta3",
            "-d",
            "-s",
            pd.original,
            pd.patch,
            pd.out_file,
        ],
        check=True,
    )


def _make_xdelta_patcher(work_dir):
    def _internal_do_xdelta(original):
        base = os.path.basename(original)
        out_file = os.path.join(work_dir, base)
        pd = _make_patch_data(original, out_file)
        _do_xdelta(pd)

    return _internal_do_xdelta


def _patch_scaffolding(rom, args, work_fn, execute_fn):
    pi = rph.patch.build_patch_info(rom, "xdelta")
    if not pi.files_to_patch:
        execute_fn(args, needs_cleanup=False)
    else:
        work_fn(pi)


def run(*, rom, work_dir, args, execute_fn=rph.cli.run_command):
    def _patch_in_work_dir(pi):
        temp_dir = os.path.join(work_dir, str(os.getpid()))
        os.makedirs(temp_dir, exist_ok=True)
        try:
            rph.patch.do_patch_work(pi, temp_dir, _make_xdelta_patcher(temp_dir))
            target = os.path.join(temp_dir, os.path.basename(rom))
            rph.cli.replace_or_append_arg(args, rom, target)

            # everything is patched, execute
            execute_fn(args)

        finally:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)

    _patch_scaffolding(rom, args, _patch_in_work_dir, execute_fn)


def _need_to_patch(original_rom, patch, current_rom):
    current_mtime = os.path.getmtime(current_rom)
    if current_mtime < os.path.getmtime(patch):
        # patch is newer
        return True
    if current_mtime < os.path.getmtime(original_rom):
        # original file has been updated
        return True
    # current version of the rom is newer than the patch or base
    return False


def run_in_place(*, rom, args, execute_fn=rph.cli.run_command):
    def _patch_in_place(pi):
        for f in pi.files_to_patch:
            must_patch = False
            backup_rom = f"{f}.rph-backup"
            if not os.path.exists(backup_rom):
                shutil.copy2(f, backup_rom)
                must_patch = True
            temp_path = f"{f}.rph-work"
            pd = _make_patch_data(f, temp_path)
            # Hacky, but setting backup_rom manually gets us the proper value
            # for pd.patch.  If backup_rom is passed directly to
            # _make_patch_data, then the expected patch would look like
            # Game.iso.xdelta (backup_rom = Game.iso.rph-backup)
            pd.original = backup_rom
            if not must_patch:
                # check mtimes to see if we need to update our version
                must_patch = _need_to_patch(backup_rom, pd.patch, f)
            if must_patch:
                try:
                    _do_xdelta(pd)
                    os.replace(pd.out_file, f)
                finally:
                    if os.path.exists(temp_path):
                        os.remove(temp_path)

        # everything is patched in place
        execute_fn(args, needs_cleanup=False)

    _patch_scaffolding(rom, args, _patch_in_place, execute_fn)
