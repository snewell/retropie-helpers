import struct
import sys


def parse_overrides(path):
    overrides = {}
    section = None
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.split("#", 1)[0].rstrip()
            if not line.strip():
                continue
            if not line.startswith(" ") and line.endswith(":"):
                section = line[:-1]
                overrides.setdefault(section, {})
            elif section and ":" in line:
                k, v = line.lstrip().split(":", 1)
                overrides[section][k.strip()] = v.strip()
    return overrides


def apply_overrides(base_path, overrides):
    section = None
    out_lines = []
    with open(base_path, "r", encoding="utf-8") as f:
        for raw in f:
            stripped = raw.strip()
            if not raw.startswith(" ") and stripped.endswith(":"):
                section = stripped[:-1]
                out_lines.append(raw)
            elif section in overrides and ":" in raw:
                indent = raw[: len(raw) - len(raw.lstrip())]
                k = raw.lstrip().split(":", 1)[0].strip()
                if k in overrides[section]:
                    out_lines.append(f"{indent}{k}: {overrides[section][k]}\n")
                    continue
                out_lines.append(raw)
            else:
                out_lines.append(raw)

    return "".join(out_lines)


def parse_sfo(filepath):
    with open(filepath, "rb") as f:
        data = f.read()

    # 1. Parse the 20-byte header (all little-endian)
    magic, version, key_table_offset, data_table_offset, entry_count = struct.unpack(
        "<4sIIII", data[:20]
    )
    if magic != b"\x00PSF":
        raise ValueError(f"Invalid PARAM.SFO magic bytes: {magic!r}")

    params = {}
    # 2. Loop through the 16-byte index entries starting at byte 20
    for i in range(entry_count):
        offset = 20 + (i * 16)
        (
            key_offset,
            data_fmt,
            data_len,
            data_max_len,
            data_offset,
        ) = struct.unpack("<HHIII", data[offset : offset + 16])

        # 3. Read null-terminated key from the key table
        k_start = key_table_offset + key_offset
        k_end = data.find(b"\x00", k_start)
        key = data[k_start:k_end].decode("utf-8")

        # 4. Read value from the data table
        v_start = data_table_offset + data_offset
        raw_val = data[v_start : v_start + data_len]

        if data_fmt == 0x0204:  # UTF-8 string (null-terminated)
            val = raw_val.rstrip(b"\x00").decode("utf-8", errors="replace")
        elif data_fmt == 0x0404:  # 32-bit unsigned integer
            val = struct.unpack("<I", raw_val)[0]
        else:  # 0x0004 (UTF-8 special / raw bytes)
            val = raw_val

        params[key] = val

    return params


def get_title_id(sfo_path):
    data = parse_sfo(sfo_path)
    return data.get("TITLE_ID")
