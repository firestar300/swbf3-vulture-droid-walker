"""Writes a droid fighter anim.war from scratch (layout learnt from droidfighter_new_landing / droidfighter_take_off):
header, bone table (hash, pos track, rot track as word offsets from 0x10), tracks, 'visibili' block, fix table. No sound tags.
pos key = (time, x, y, z) in u16, values biased 0x7fff; rot key = time u16 + u32 quaternion (see animfmt.pack: z, y, x)."""
import struct
def build(template, tracks, t0, t1, extra=()):
    """template: an Anim (animfmt) giving bone order and default tracks; tracks: {hash: (poskeys or None, rotkeys or None)};
    extra: more bones after the template's, [(hash, poskeys, rotkeys)] (pos flags 0x20c8, rot flags 0x3106 as every droid track)"""
    nb = len(template.bones) + len(extra)
    body = bytearray(); table = []
    base = 0x34 + 8 * nb
    def put(b):
        nonlocal body
        off = base + len(body); assert off % 4 == 0
        body += b; body += b'\0' * (-len(body) % 4); return (off - 0x10) // 4
    for h, (pf, pk), (rf, rk), A, B in template.bones:
        npk, nrk = tracks.get(h, (None, None))
        pk = npk if npk is not None else pk; rk = nrk if nrk is not None else rk
        a = put(struct.pack('>HH', len(pk), pf) + b''.join(struct.pack('>4H', *k) for k in pk))
        b = put(struct.pack('>HH', len(rk), rf) + b''.join(struct.pack('>HI', *k) for k in rk))
        table.append((h, a, b))
    for h, pk, rk in extra:
        a = put(struct.pack('>HH', len(pk), 0x20c8) + b''.join(struct.pack('>4H', *k) for k in pk))
        b = put(struct.pack('>HH', len(rk), 0x3106) + b''.join(struct.pack('>HI', *k) for k in rk))
        table.append((h, a, b))
    tail = base + len(body)
    d = bytearray(template.raw[:0x34])
    struct.pack_into('>HH', d, 0x10, 0, nb)
    struct.pack_into('>ff', d, 0x18, t0, t1)
    struct.pack_into('>HH', d, 0x2c, 9, (tail - 0x10) // 4)
    struct.pack_into('>I', d, 0x30, 0)
    for h, a, b in table: d += struct.pack('>IHH', h, a, b)
    d += body
    d += b'visibili' + struct.pack('>III', 0xa928fba6, tail + 0x10, 0x00010048) + struct.pack('>ff', 0.0, 1.0)
    fix = len(d)
    struct.pack_into('>I', d, 0, fix)
    d += struct.pack('>III', 2, 0x0c, tail + 0x0c)
    return bytes(d)
