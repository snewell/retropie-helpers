import unittest.mock


class _NoCleanupExecution(RuntimeError):
    pass


def execute_in_place(test, exec_fn, *args, **kwargs):
    def _execute(args, *, needs_cleanup):
        if not needs_cleanup:
            raise _NoCleanupExecution

    with test.assertRaises(_NoCleanupExecution):
        exec_fn(*args, **kwargs, execute_fn=_execute)


def mock_iterate_files(entries):
    def _exec(filename, file_cb):
        for f in entries:
            file_cb(f)

    return _exec


def build_cue_data(cue_entries):
    ret = ""
    for ce in cue_entries:
        ret += f'FILE "{ce}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'
    return ret


def build_gdi_data(gdi_entries):
    ret = f"{len(gdi_entries)}\n"
    for index, ge in enumerate(gdi_entries):
        ret += f'{index} 0 4 2352 "{ge}" 0\n'
    return ret


def make_path_exists(t, existing_files):
    def _fn(filename):
        return filename in existing_files

    return _fn


def make_path_exists_patch(t, existing_files):
    return unittest.mock.patch("os.path.exists", make_path_exists(t, existing_files))


def make_get_mtime(t, time_map):
    def _fn(filename):
        mtime = time_map.get(filename)
        if mtime is not None:
            return mtime
        t.fail(f"Unexpected file: {filename}")

    return _fn


def make_get_mtime_patch(t, existing_files):
    return unittest.mock.patch("os.path.getmtime", make_get_mtime(t, existing_files))
