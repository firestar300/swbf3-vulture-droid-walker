"""Assembler for the game's compiled scripts (.omv, 'VMO' version 10).
File: 'VMO\\0', version, file size, isLibrary, then (pc counts 32-bit words from here, offset 0x10):
context hash, 0, 0, number of callbacks, (3, pc) per callback, string table size, strings, code."""
import struct, pickle, os
HERE = os.path.dirname(os.path.abspath(__file__))
FUNCS = pickle.load(open(os.path.join(HERE, 'ctxfuncs.pkl'), 'rb'))   # (name, signature, doc, hasOptional) in index order
FIDX = {f[0]: i for i, f in enumerate(FUNCS)}
SIZE = {'void': 0, 'int': 1, 'float': 1, 'boolean': 1, 'string': 1, 'propRef': 5, 'vector': 3, 'char16': 4, 'callbackfunc': 1}
OPS = dict(PUSH=0x00, NATIVE=0x01, LIBCALL=0x02, JMP=0x03, GLOAD=0x05, GSTORE=0x06, I2F=0x07, F2I=0x08, GLOBALS=0x09,
           ADD=0x0a, SUB=0x0b, MUL=0x0c, DIV=0x0d, FADD=0x0e, FSUB=0x0f, FMUL=0x10, FDIV=0x11, NEG=0x12, FNEG=0x13,
           EQ=0x14, NE=0x15, GT=0x16, BOOL=0x20, AND=0x22, OR=0x23, NOT=0x24, JZ=0x25, JNZ=0x26, POPN=0x27, RET=0x2b, END=0x2d,
           LSTORE=0x2e, LLOAD=0x2f, STR=0x33)
CONTEXT_HASH = 0xc4360afd

class Asm:
    def __init__(s):
        s.code = []; s.labels = {}; s.strs = bytearray(); s.sidx = {}; s.cbs = []
    def op(s, name, arg=None):
        s.code.append(OPS[name])
        if arg is not None: s.code.append(arg)
    def label(s, n): s.labels[n] = len(s.code)
    def jump(s, name, lab): s.code += [OPS[name], ('L', lab)]
    def pushf(s, x): s.op('PUSH', struct.unpack('>I', struct.pack('>f', x))[0])
    def pushi(s, x): s.op('PUSH', x & 0xffffffff)
    def string(s, t):
        if t not in s.sidx:
            s.sidx[t] = len(s.strs); b = t.encode('latin1') + b'\0'
            s.strs += b + b'\xff' * ((len(t) + 3 + 3) // 4 * 4 - len(b))
        s.pushi(s.sidx[t]); s.op('STR')
    def native(s, name):
        """call a native; its arguments must already be on the stack, last argument pushed first"""
        f = FUNCS[FIDX[name]]; assert not f[3], 'optional arguments not handled: ' + name
        sig = f[1].split(None, 1); ret = SIZE[sig[0]]; n = 0
        for a in (sig[1].split(',') if len(sig) > 1 and sig[1].strip() != 'void' else []):
            n += SIZE[a.split()[0]]
        s.pushi(n << 16 | ret); s.op('NATIVE', FIDX[name])
    def callback(s, lab): s.cbs.append(lab); return len(s.cbs) - 1
    def build(s):
        base = 4 + 2 * len(s.cbs) + 1 + len(s.strs) // 4
        res = lambda x: s.labels[x[1]] + base if isinstance(x, tuple) else x
        words = [CONTEXT_HASH, 0, 0, len(s.cbs)]
        for lab in s.cbs: words += [3, s.labels[lab] + base]
        body = struct.pack('>%dI' % len(words), *words) + struct.pack('>I', len(s.strs)) + bytes(s.strs)
        body += struct.pack('>%dI' % len(s.code), *[res(x) for x in s.code])
        return b'VMO\0' + struct.pack('>III', 10, 16 + len(body), 0) + body
