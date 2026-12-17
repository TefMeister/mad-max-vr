"""memscan.py - find a float in a running game's memory, narrow it down, read it, write it (held).

    python memscan.py scan   <pid> <out.json> <value> [<value> ...] [--tol 0.0005] [--exe-only]
    python memscan.py filter <pid> <in.json> <out.json> <value> [--tol 0.0005]     keep addresses now holding value
    python memscan.py changed <pid> <in.json> <out.json>                              keep addresses whose value changed
    python memscan.py read   <pid> <in.json> [--max 50]
    python memscan.py write  <pid> <hexaddr|in.json> <value> [--hold SECONDS]       write once or keep writing

Read-only by default; `write` is the only call that changes the game. Floats only, 4-byte aligned.
"""
import ctypes, ctypes.wintypes as W, json, sys, time
import numpy as np

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
PROCESS_ALL = 0x0438  # VM_READ | VM_WRITE | VM_OPERATION | QUERY_INFORMATION

class MBI(ctypes.Structure):
    _fields_ = [("BaseAddress", ctypes.c_void_p), ("AllocationBase", ctypes.c_void_p), ("AllocationProtect", W.DWORD),
                ("PartitionId", W.WORD), ("RegionSize", ctypes.c_size_t), ("State", W.DWORD), ("Protect", W.DWORD),
                ("Type", W.DWORD)]

k32.VirtualQueryEx.argtypes = [W.HANDLE, ctypes.c_void_p, ctypes.POINTER(MBI), ctypes.c_size_t]
k32.ReadProcessMemory.argtypes = [W.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.WriteProcessMemory.argtypes = [W.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.OpenProcess.restype = W.HANDLE

def openp(pid):
    h = k32.OpenProcess(PROCESS_ALL, False, int(pid))
    if not h: sys.exit("cannot open process %s (error %d)" % (pid, ctypes.get_last_error()))
    return h

def regions(h):
    addr, m = 0, MBI()
    while k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(m), ctypes.sizeof(m)):
        base = m.BaseAddress or 0
        if m.State == 0x1000 and m.Protect in (0x04, 0x40, 0x08, 0x80) and not (m.Protect & 0x100):
            yield base, m.RegionSize
        addr = base + m.RegionSize
        if addr >= 0x7FFFFFFFFFFF: break

def readb(h, addr, n):
    buf = ctypes.create_string_buffer(n); got = ctypes.c_size_t(0)
    if not k32.ReadProcessMemory(h, ctypes.c_void_p(addr), buf, n, ctypes.byref(got)): return None
    return buf.raw[:got.value]

def readf(h, addr):
    b = readb(h, addr, 4)
    return None if not b or len(b) < 4 else float(np.frombuffer(b, np.float32)[0])

def opt(args, name, default):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return type(default)(v)
    return default

def main():
    a = sys.argv[1:]
    tol = opt(a, "--tol", 0.0005); mx = opt(a, "--max", 50); hold = opt(a, "--hold", 0.0)
    cmd, pid = a[0], a[1]; h = openp(pid)
    if cmd == "scan":
        out, vals = a[2], [float(x) for x in a[3:]]
        hits = {}
        for base, size in regions(h):
            for off in range(0, size, 1 << 24):
                n = min(1 << 24, size - off); b = readb(h, base + off, n)
                if not b: continue
                arr = np.frombuffer(b[:len(b) // 4 * 4], np.float32)
                for v in vals:
                    idx = np.nonzero(np.abs(arr - np.float32(v)) <= tol)[0]
                    for i in idx: hits[hex(base + off + int(i) * 4)] = [v, float(arr[i])]
        json.dump(hits, open(out, "w")); print("%d hits" % len(hits))
        by = {}
        for k, (v, _) in hits.items(): by[v] = by.get(v, 0) + 1
        for v, c in by.items(): print("  %.6f: %d" % (v, c))
    elif cmd in ("filter", "changed"):
        src, out = a[2], a[3]; hits = json.load(open(src)); keep = {}
        v = float(a[4]) if cmd == "filter" else None
        for k, (tv, old) in hits.items():
            now = readf(h, int(k, 16))
            if now is None: continue
            if cmd == "filter" and abs(now - v) <= tol: keep[k] = [tv, now]
            if cmd == "changed" and now != old: keep[k] = [tv, now]
        json.dump(keep, open(out, "w")); print("%d of %d kept" % (len(keep), len(hits)))
        for k in list(keep)[:mx]: print(" ", k, keep[k])
    elif cmd == "read":
        hits = json.load(open(a[2]))
        for k in list(hits)[:mx]: print(k, hits[k], "now", readf(h, int(k, 16)))
    elif cmd == "write":
        tgt, v = a[2], float(a[3])
        addrs = [int(tgt, 16)] if tgt.startswith("0x") else [int(k, 16) for k in json.load(open(tgt))]
        data = np.float32(v).tobytes(); end = time.time() + hold
        while True:
            for ad in addrs:
                k32.WriteProcessMemory(h, ctypes.c_void_p(ad), data, 4, None)
            if time.time() >= end: break
            time.sleep(0.002)
        print("wrote %g to %d address(es)" % (v, len(addrs)))

if __name__ == "__main__":
    main()
