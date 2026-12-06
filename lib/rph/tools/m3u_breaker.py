import os
import os.path
import shutil

import rph.cli
import rph.files


def _do_tracklist(original_file, iterator_fn):
    base_dir = os.path.dirname(original_file)

    ret = []

    def _check_track(track_file):
        track_dir = os.path.dirname(track_file)
        if track_dir != "":
            raise RuntimeError("track files must all be in the same directory")
        ret.append(os.path.join(base_dir, track_file))

    iterator_fn(original_file, _check_track)
    return ret


def _make_do_tracklist(iterator_fn):
    return lambda f: _do_tracklist(f, iterator_fn)


_SPECIAL_EXTENSIONS = {
    ".cue": _make_do_tracklist(rph.files.iterate_cue_tracks),
    ".gdi": _make_do_tracklist(rph.files.iterate_gdi_tracks),
}


def _build_file_list(rom):
    m3u_path = os.path.dirname(rom)
    file_list = []

    def _cb(m3u_part):
        _, ext = os.path.splitext(m3u_part)
        full_path = os.path.join(m3u_path, m3u_part)
        fn = _SPECIAL_EXTENSIONS.get(ext)
        if fn:
            extra_files = fn(full_path)
            file_list.extend(extra_files)
        file_list.append(full_path)

    rph.files.iterate_m3u_files(rom, _cb)
    return file_list


def run(*, rom, work_dir, args, execute_fn=rph.cli.run_command):
    _, ext = os.path.splitext(rom)
    if ext != ".m3u":
        # nothing to do, so just move on
        execute_fn(args, needs_cleanup=False)
        return None

    file_list = _build_file_list(rom)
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
