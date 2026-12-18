"""Readers and writers for the Total War: Warhammer III file formats this mod uses.

- PFH5 pack files (uncompressed, type Mod)
- DB tables (binary, RPFM layout), for the tables listed in schema.py
- .loc text files
"""
import struct

from schema import TABLES

PACK_TYPE_MOD = 3
GUID_MARKER = b'\xfd\xfe\xfc\xff'
VERSION_MARKER = b'\xfc\xfd\xfe\xff'


# ---------------------------------------------------------------- strings

def _rd_s8(d, o):
    n, = struct.unpack_from('<H', d, o)
    return d[o + 2:o + 2 + n].decode('utf-8'), o + 2 + n


def _rd_s16(d, o):
    n, = struct.unpack_from('<H', d, o)
    return d[o + 2:o + 2 + 2 * n].decode('utf-16-le'), o + 2 + 2 * n


def _wr_s8(s):
    b = s.encode('utf-8')
    return struct.pack('<H', len(b)) + b


def _wr_s16(s):
    return struct.pack('<H', len(s)) + s.encode('utf-16-le')


# ---------------------------------------------------------------- pack files

def read_pack(path):
    d = open(path, 'rb').read()
    if d[:4] != b'PFH5':
        raise ValueError(f'{path}: not a PFH5 pack')
    ptype, pf_count, pf_size, count, index_size, ts = struct.unpack_from('<6I', d, 4)
    if pf_count or pf_size:
        raise ValueError(f'{path}: pack references other packs, not supported')
    o = 28
    entries = []
    for _ in range(count):
        size, = struct.unpack_from('<I', d, o)
        compressed = d[o + 4]
        end = d.index(b'\0', o + 5)
        name = d[o + 5:end].decode('utf-8')
        o = end + 1
        if compressed:
            raise ValueError(f'{path}: {name} is compressed; save the pack uncompressed in RPFM')
        entries.append((name, size))
    files = []
    for name, size in entries:
        files.append((name, d[o:o + size]))
        o += size
    return {'type': ptype, 'timestamp': ts, 'files': files}


def write_pack(path, files, timestamp, ptype=PACK_TYPE_MOD):
    """files: list of (pack path with backslashes, bytes). Written sorted, like RPFM."""
    files = sorted(files, key=lambda f: f[0].lower())
    index = b''.join(struct.pack('<I', len(data)) + b'\0' + name.encode('utf-8') + b'\0'
                     for name, data in files)
    header = b'PFH5' + struct.pack('<6I', ptype, 0, 0, len(files), len(index), timestamp)
    with open(path, 'wb') as f:
        f.write(header + index + b''.join(data for _, data in files))


# ---------------------------------------------------------------- DB tables

def _rd_field(t, d, o):
    if t == 'StringU8':
        return _rd_s8(d, o)
    if t == 'OptionalStringU8':
        if d[o]:
            return _rd_s8(d, o + 1)
        return None, o + 1
    if t == 'Boolean':
        return bool(d[o]), o + 1
    if t == 'I32':
        return struct.unpack_from('<i', d, o)[0], o + 4
    if t == 'I64':
        return struct.unpack_from('<q', d, o)[0], o + 8
    if t == 'F32':
        return struct.unpack_from('<f', d, o)[0], o + 4
    raise ValueError(f'unsupported field type {t}')


def _wr_field(t, v):
    if t == 'StringU8':
        return _wr_s8(v)
    if t == 'OptionalStringU8':
        return b'\0' if v is None else b'\1' + _wr_s8(v)
    if t == 'Boolean':
        return b'\1' if v else b'\0'
    if t == 'I32':
        return struct.pack('<i', v)
    if t == 'I64':
        return struct.pack('<q', v)
    if t == 'F32':
        return struct.pack('<f', v)
    raise ValueError(f'unsupported field type {t}')


def read_table(table, d):
    o = 0
    guid = None
    if d[:4] == GUID_MARKER:
        guid, o = _rd_s16(d, 4)
    version = 0
    if d[o:o + 4] == VERSION_MARKER:
        version, = struct.unpack_from('<I', d, o + 4)
        o += 8
    o += 1  # always 1
    count, = struct.unpack_from('<I', d, o)
    o += 4
    fields = TABLES[(table, version)]
    rows = []
    for _ in range(count):
        row = []
        for _, t in fields:
            v, o = _rd_field(t, d, o)
            row.append(v)
        rows.append(row)
    if o != len(d):
        raise ValueError(f'{table}: {len(d) - o} bytes left over, schema mismatch')
    return {'version': version, 'guid': guid, 'rows': rows}


def write_table(table, version, guid, rows):
    fields = TABLES[(table, version)]
    out = b''
    if guid is not None:
        out += GUID_MARKER + _wr_s16(guid)
    if version:
        out += VERSION_MARKER + struct.pack('<I', version)
    out += b'\1' + struct.pack('<I', len(rows))
    for row in rows:
        if len(row) != len(fields):
            raise ValueError(f'{table}: row has {len(row)} values, expected {len(fields)}: {row}')
        out += b''.join(_wr_field(t, v) for (_, t), v in zip(fields, row))
    return out


# ---------------------------------------------------------------- .loc files

def read_loc(d):
    if d[:6] != b'\xff\xfeLOC\x00':
        raise ValueError('not a .loc file')
    version, count = struct.unpack_from('<II', d, 6)
    o = 14
    rows = []
    for _ in range(count):
        key, o = _rd_s16(d, o)
        text, o = _rd_s16(d, o)
        rows.append([key, text, bool(d[o])])
        o += 1
    return {'version': version, 'rows': rows}


def write_loc(rows, version=1):
    out = b'\xff\xfeLOC\x00' + struct.pack('<II', version, len(rows))
    for key, text, tooltip in rows:
        out += _wr_s16(key) + _wr_s16(text) + (b'\1' if tooltip else b'\0')
    return out
