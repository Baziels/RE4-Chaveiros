import ctypes as c, struct as s, subprocess, re

k = c.WinDLL("kernel32")
pid, b = map(
    int,
    subprocess.check_output(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "(Get-Process re4).Id;(Get-Process re4).MainModule.BaseAddress",
        ],
        creationflags=subprocess.CREATE_NO_WINDOW,
        stderr=subprocess.DEVNULL,
    ).split(),
)
h = k.OpenProcess(0x410, 0, pid)


def r(a, n):
    buf = c.create_string_buffer(n)
    return buf.raw if k.ReadProcessMemory(h, c.c_void_p(a), buf, n, None) else b""


def regions():
    a = 0
    while True:
        m = c.create_string_buffer(48)
        if not k.VirtualQueryEx(h, c.c_void_p(a), m, 48):
            break
        x, sz, state, prot = s.unpack_from("Q16xQII", m.raw)
        if state == 4096 and prot in (2, 4, 8, 32, 64, 128):
            yield x, sz
        a = x + sz
