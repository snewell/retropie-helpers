import os
import os.path
import shutil

import rph.cli
import rph.files


def run(*, rom, work_dir, args, execute_fn=rph.cli.run_command):
    work_dir = os.path.join(work_dir, str(os.getpid()))
    _, ext = os.path.splitext(rom)
    file_list = []
    if ext == ".m3u":
        # do work
        m3u_path = os.path.dirname(rom)

        def _cb(m3u_part):
            file_list.append(os.path.join(m3u_path, m3u_part))

        rph.files.iterate_m3u_files(rom, _cb)
    try:
        if len(file_list) > 0:
            # we need to break it
            if len(file_list) > 1:
                # we need a workdir and to symlink
                os.makedirs(work_dir, exist_ok=True)
                for i, f in enumerate(file_list):
                    # TODO: handle cue/gdi
                    bn = os.path.basename(f)
                    tn = os.path.join(work_dir, bn)
                    os.symlink(f, tn)
                    file_list[i] = tn

            # replace/append the updated path
            replaced = False
            for i in range(len(args)):
                if args[i] == rom:
                    args[i] = file_list[0]
                    replaced = True
            if not replaced:
                args.append(file_list[0])

        execute_fn(args)
    finally:
        if os.path.exists(work_dir):
            shutil.rmtree(work_dir)
