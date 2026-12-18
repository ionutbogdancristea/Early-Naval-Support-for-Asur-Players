"""Reading and writing the repo's TSV files.

DB table TSV:
    line 1: #<table name>;<table version>;<table GUID>
    line 2: column names
    rest:   one row per line, tab-separated

Values: booleans are true/false; an optional text column that is unset is written as <none>.
Tabs and line breaks inside values are written as \\t and \\n.
"""
import struct

NONE = '<none>'


def _esc(s):
    return s.replace('\\', '\\\\').replace('\t', '\\t').replace('\n', '\\n')


def _unesc(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            out.append({'t': '\t', 'n': '\n', '\\': '\\'}.get(s[i + 1], s[i + 1]))
            i += 2
        else:
            out.append(s[i])
            i += 1
    return ''.join(out)


def _f32_text(v):
    # shortest text that gives back the same 32-bit float
    for digits in range(1, 18):
        t = f'{v:.{digits}g}'
        if struct.pack('<f', float(t)) == struct.pack('<f', v):
            return t
    return repr(v)


def to_text(t, v):
    if t == 'Boolean':
        return 'true' if v else 'false'
    if t == 'OptionalStringU8' and v is None:
        return NONE
    if t == 'F32':
        return _f32_text(v)
    if t in ('I32', 'I64'):
        return str(v)
    return _esc(v)


def from_text(t, s):
    if t == 'Boolean':
        if s not in ('true', 'false'):
            raise ValueError(f'expected true/false, got {s!r}')
        return s == 'true'
    if t == 'OptionalStringU8' and s == NONE:
        return None
    if t == 'F32':
        return float(s)
    if t in ('I32', 'I64'):
        return int(s)
    return _unesc(s)


def write_table_tsv(path, table, version, guid, fields, rows):
    lines = [f'#{table};{version};{guid or ""}', '\t'.join(n for n, _ in fields)]
    for row in rows:
        lines.append('\t'.join(to_text(t, v) for (_, t), v in zip(fields, row)))
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def read_table_tsv(path, schema):
    with open(path, encoding='utf-8') as f:
        lines = [l.rstrip('\r\n') for l in f if l.strip()]
    if not lines[0].startswith('#'):
        raise ValueError(f'{path}: first line must be #table;version;guid')
    table, version, guid = lines[0][1:].split(';')
    version = int(version)
    fields = schema[(table, version)]
    if lines[1].split('\t') != [n for n, _ in fields]:
        raise ValueError(f'{path}: column names do not match {table} version {version}')
    rows = []
    for n, line in enumerate(lines[2:], start=3):
        cells = line.split('\t')
        if len(cells) != len(fields):
            raise ValueError(f'{path} line {n}: {len(cells)} values, expected {len(fields)}')
        rows.append([from_text(t, c) for (_, t), c in zip(fields, cells)])
    return table, version, guid or None, rows


def write_loc_tsv(path, version, rows):
    lines = [f'#loc;{version}', 'key\ttext\ttooltip']
    lines += [f'{_esc(k)}\t{_esc(v)}\t{"true" if tip else "false"}' for k, v, tip in rows]
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def read_loc_tsv(path):
    with open(path, encoding='utf-8') as f:
        lines = [l.rstrip('\r\n') for l in f if l.strip()]
    version = int(lines[0].split(';')[1])
    rows = []
    for n, line in enumerate(lines[2:], start=3):
        cells = line.split('\t')
        if len(cells) != 3:
            raise ValueError(f'{path} line {n}: expected key, text, tooltip')
        rows.append([_unesc(cells[0]), _unesc(cells[1]), cells[2] == 'true'])
    return version, rows
