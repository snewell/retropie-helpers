from dataclasses import dataclass

import os.path
import pathlib
import re
import shlex
import shutil


def _iterate_tracklist_file(filename, pattern, track_cb):
    with open(filename, "r", encoding="utf-8") as track_file:
        for line in track_file:
            m = pattern.match(line)
            if m:
                track_cb(m.group(1))


_CUE_FILE_PATTERN = re.compile(r'^\s*FILE\s+"([^"]+)"', re.IGNORECASE)


def iterate_cue_tracks(filename, track_cb):
    _iterate_tracklist_file(filename, _CUE_FILE_PATTERN, track_cb)


def iterate_gdi_tracks(filename, track_cb):
    with open(filename, "r", encoding="utf-8") as track_file:
        for line in track_file:
            cleaned_line = line.strip()
            if cleaned_line:
                tokens = shlex.split(cleaned_line)

                # A valid GDI track row strictly requires at least 6 standard columns:
                # Tracknum, Start-Sector, Mode, Sector-Size, Filename, Filename-Offset
                if len(tokens) >= 6 and tokens[0].isdigit():
                    filename_token = tokens[4]
                    track_cb(filename_token)


def iterate_m3u_files(filename, file_cb):
    with open(filename, "r", encoding="utf-8") as m3u_file:
        for line in m3u_file:
            cleaned_line = line.strip()
            # Explicitly ignore empty lines and metadata/comment tags
            if not cleaned_line or cleaned_line.startswith("#"):
                continue
            file_cb(line.rstrip())


@dataclass
class ImitateData:
    original: str
    target: str

    def __init__(self, original, target):
        self.original = original
        self.target = target


def imitate_files(data, work_fn):
    last_index = 0
    try:
        for i, d in enumerate(data):
            if os.path.isfile(d.original):
                shutil.copy2(d.original, d.target)
            last_index = i + 1

        work_fn()
    finally:
        for d in data[:last_index]:
            if os.path.isfile(d.target):
                if os.path.isfile(d.original):
                    # only copy if the new file is newer
                    if os.path.getmtime(d.original) < os.path.getmtime(d.target):
                        shutil.copy2(d.target, d.original)
                else:
                    # old file doesn't exist, so copy the new one back unconditioally
                    shutil.copy2(d.target, d.original)
