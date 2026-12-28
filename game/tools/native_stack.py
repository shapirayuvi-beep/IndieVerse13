"""Where in the compiled parts (Panda3D, graphics driver) a thread is right now. Windows only, for perf_baseline.py with PERF_WHY=1.

The thread is held for a moment, the top of its stack is copied, and it goes on; the names are looked up afterwards."""
import ctypes as C, struct
from ctypes import wintypes as W
k, d, ps = C.WinDLL('kernel32', use_last_error=True), C.WinDLL('dbghelp'), C.WinDLL('psapi')
k.OpenThread.restype = W.HANDLE; k.GetCurrentProcess.restype = W.HANDLE; me = W.HANDLE(k.GetCurrentProcess())
k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
ctx = (C.c_ubyte * (1232 + 16))(); at = (C.addressof(ctx) + 15) & ~15; SIZE = 24000; room = (C.c_ubyte * SIZE)(); got = C.c_size_t()
ready = False


class Sym(C.Structure):
    _fields_ = [('SizeOfStruct', W.ULONG), ('TypeIndex', W.ULONG), ('Reserved', C.c_uint64 * 2), ('Index', W.ULONG), ('Size', W.ULONG), ('ModBase', C.c_uint64), ('Flags', W.ULONG), ('Value', C.c_uint64),
                ('Address', C.c_uint64), ('Register', W.ULONG), ('Scope', W.ULONG), ('Tag', W.ULONG), ('NameLen', W.ULONG), ('MaxNameLen', W.ULONG), ('Name', C.c_char * 400)]


def look(thread):
    """[address where it is, then everything on its stack that looks like a return address]"""
    h = W.HANDLE(k.OpenThread(0x0002 | 0x0008 | 0x0040, False, thread)); C.memset(at, 0, 1232); C.c_uint32.from_address(at + 48).value = 0x100001
    k.SuspendThread(h); ok = k.GetThreadContext(h, C.c_void_p(at)); sp = C.c_uint64.from_address(at + 152).value; k.ReadProcessMemory(me, sp, room, SIZE, C.byref(got)); k.ResumeThread(h); k.CloseHandle(h)
    return [C.c_uint64.from_address(at + 248).value] + list(struct.unpack(f'<{got.value // 8}Q', bytes(room)[:got.value // 8 * 8])) if ok else []


def names(addresses, most=14):
    """the first few of them that lie in a module, as module!function"""
    global ready
    if not ready:
        d.SymSetOptions(0x2 | 0x4); d.SymInitialize(me, None, True); ready = True
    out = []; name = C.create_unicode_buffer(260); mod = W.HMODULE()
    for a in addresses:
        if a < 0x10000 or not k.GetModuleHandleExW(0x4 | 0x2, C.c_void_p(a), C.byref(mod)) or not mod.value:
            continue
        ps.GetModuleBaseNameW(me, mod, name, 260); s = Sym(); s.SizeOfStruct = 88; s.MaxNameLen = 399; off = C.c_uint64(); d.SymFromAddr.argtypes = [W.HANDLE, C.c_uint64, C.c_void_p, C.c_void_p]
        f = s.Name.decode(errors='replace') if d.SymFromAddr(me, a, C.byref(off), C.byref(s)) else '?'
        q = f'{name.value}!{f[:70]}'
        if not out or out[-1] != q:
            out.append(q)
        if len(out) >= most:
            break
    return out
