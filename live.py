import tkinter as tk
from tkinter import ttk
import sys, time, threading, queue, unicodedata, importlib, os, pathlib, traceback

events = queue.Queue()
test = "--test" in sys.argv


def connect():
    global mem, mapa
    if "mem" in sys.modules:
        importlib.reload(sys.modules["mem"])
    import mem

    if "mapa" in sys.modules:
        importlib.reload(sys.modules["mapa"])
    import mapa

    if not mem.h:
        raise RuntimeError("Sem acesso ao RE4")


def vt(i):
    return mapa.q(mapa.q(mem.b + 0x97F1DD0 + 96) + 72 * i + 64)


def locate(M):
    pattern = mem.s.pack("Q", vt(0x2876))
    blocks = sorted(
        ((a, n) for a, n in mem.regions() if a < mem.b and n >= 4096),
        key=lambda z: abs(z[0] - M),
    )
    for a, n in blocks:
        for x in range(a, a + n, 8388608):
            d = mem.r(x, min(a + n - x, 8388608))
            for m in mem.re.finditer(mem.re.escape(pattern), d):
                z = x + m.start()
                try:
                    if mapa.q(z + 32) and mapa.u(z + 8) > 0 and mapa.q(z) == vt(0x2876):
                        return z
                except mem.s.error:
                    pass
    raise RuntimeError("Inventário indisponível")


def inventory(I):
    q, u = mapa.q, mapa.u
    assert q(I) == vt(0x2876)
    D = q(I + 32)
    N = u(D + 32)
    assert 0 < N < 128
    for j in range(N):
        ctrl = q(q(D + 24) + 48 + j * 24)
        if not ctrl or q(ctrl) != vt(0xC049):
            continue
        L = q(q(ctrl + 160) + 32)
        n = u(L + 24)
        ver = u(L + 28)
        assert 0 <= n <= 4096
        A = q(L + 16)
        assert n <= u(A + 28)
        counts = [0] * 30
        for k in range(n):
            entry = q(A + 32 + 8 * k)
            assert q(entry) == vt(0x12C7F)
            item = q(entry + 16)
            idx, rem = divmod(u(item + 40) - 127200000, 1600)
            if not rem and 0 <= idx < 30:
                amt = u(item + 52)
                assert amt <= 10000
                counts[idx] += amt
        assert ver == u(L + 28)
        return counts
    raise RuntimeError("Aguardando inventário")


def worker():
    while True:
        try:
            events.put("Aguardando RE4 e campanha…")
            connect()
            events.put("Localizando tabelas…")
            M = mapa.manager()
            I = locate(M)
            last = None
            data = None
            while mem.r(mem.b, 2):
                try:
                    assert mapa.q(M) == vt(0x25FC6)
                    a = mapa.q(M + 88)
                    key = tuple(mapa.q(mapa.q(a + 32 + 8 * j) + 16) for j in range(4))
                    assert any(key)
                    if key != last:
                        data = mapa.read(M)
                        last = key
                    try:
                        owned = inventory(I)
                    except Exception:
                        owned = None
                    events.put((data, owned))
                except Exception:
                    last = None
                    events.put("Aguardando campanha…")
                time.sleep(0.5)
        except Exception as exc:
            if test:
                log.write_text(traceback.format_exc())
            events.put(
                "Abra o RE4 e carregue a campanha"
                if type(exc).__name__ in ("CalledProcessError", "ValueError")
                else str(exc) or "Tentando conectar…"
            )
        finally:
            if "mem" in globals() and mem.h:
                mem.k.CloseHandle(mem.h)
                mem.h = 0
        time.sleep(3)


bg = "#111719"
panel = "#1d262a"
fg = "#edf1ec"
gold = "#efc37a"
muted = "#a1b1b6"
green = "#77deb7"
root = tk.Tk()
AUTHOR = "by Baziels"
root.title(f"RE4 Chaveiros ao vivo  •  {AUTHOR}  •  v1.0.1")
root.configure(bg=bg)
root.geometry(
    f"{min(1220, root.winfo_screenwidth() - 40)}x{min(850, root.winfo_screenheight() - 90)}"
)
root.minsize(840, 570)
if test:
    root.withdraw()
    log = pathlib.Path(os.environ["TEMP"]) / "re4-live-check.txt"
root.option_add("*Font", "{Segoe UI} 10")


def line():
    f = tk.Frame(root, bg=bg)
    f.pack(fill="x", padx=18, pady=4)
    return f


def label(f, t, color=fg, size=10):
    l = tk.Label(f, text=t, bg=bg, fg=color, font=("Segoe UI", size, "bold"))
    l.pack(side="left")
    return l


def button(f, t, fn):
    tk.Button(
        f, text=t, command=fn, bg=gold, fg=bg, relief="flat", padx=12, cursor="hand2"
    ).pack(side="left", padx=4)


head = line()
label(head, "RE4   /   CHAVEIROS", gold, 16)
label(head, AUTHOR, fg, 11).pack_configure(padx=(6, 18))
status = label(head, "Conectando…", green)
top = tk.BooleanVar()
tk.Checkbutton(
    head,
    text="Sempre visível",
    variable=top,
    command=lambda: root.attributes("-topmost", top.get()),
    bg=bg,
    fg=fg,
    selectcolor=panel,
    activebackground=bg,
    activeforeground=fg,
).pack(side="right")
bar = line()
label(bar, "Próximos 10 giros     ", fg, 12)
for t, col in zip(
    ["Comum", "Raro", "Épico", "Lendário"], [fg, "#8cc9fc", "#d8acff", gold]
):
    label(bar, t + "     ", col)
label(bar, "● Já possui", green)
grid = tk.Frame(root, bg=bg)
grid.pack(fill="x", padx=18)
cells = {}
for j in range(5):
    grid.columnconfigure(j, weight=int(j > 0), uniform="paths" if j else "")
    for i in range(11):
        l = tk.Label(
            grid,
            text=str(i) if j == 0 and i else "—",
            bg=panel if i % 2 else "#182024",
            fg=muted,
            width=4 if not j else 1,
            font=("Segoe UI", 10, "bold" if i <= 1 else "normal"),
            pady=1,
        )
        l.grid(row=i, column=j, sticky="ew", padx=1)
        cells[i, j] = l
paths = ["3 pratas", "1 ouro + 2 pratas", "2 ouros + 1 prata", "3 ouros"]
controls = line()
query = tk.StringVar()
entry = tk.Entry(
    controls,
    textvariable=query,
    width=22,
    bg=panel,
    fg=fg,
    insertbackground=fg,
    relief="flat",
)
entry.pack(side="left", ipady=5)
button(controls, "Pesquisar", lambda: render())
button(controls, "Limpar", lambda: (query.set(""), choice.current(0), render()))
choice = ttk.Combobox(
    controls, state="readonly", values=["Todos", "Possui", "Faltam"], width=10
)
choice.current(0)
choice.pack(side="left", padx=6)
summary = label(controls, "", green)
hint = label(
    line(),
    "Posição a partir do próximo giro em cada fileira.  ★ indica o caminho mais curto.",
    muted,
)
style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Treeview",
    background=panel,
    fieldbackground=panel,
    foreground=fg,
    rowheight=26,
    borderwidth=0,
)
style.configure("Treeview.Heading", background="#2b393e", foreground=fg, relief="flat")
style.map("Treeview", background=[("selected", "#395858")])
box = tk.Frame(root)
box.pack(fill="both", expand=True, padx=18, pady=(0, 12))
tree = ttk.Treeview(box, columns=list(range(6)), show="headings", height=4)
for j, t in enumerate(["Chaveiro", "Inventário"] + paths):
    tree.heading(j, text=t)
    tree.column(
        j, width=[240, 120, 125, 155, 155, 125][j], anchor="center" if j else "w"
    )
scroll = ttk.Scrollbar(box, command=tree.yview)
scroll.pack(side="right", fill="y")
tree.configure(yscrollcommand=scroll.set)
tree.pack(fill="both", expand=True)
tree.tag_configure("yes", foreground=green)
tree.tag_configure("no", foreground="#f3cda7")
state = None


def norm(t):
    return unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()


def render(*args):
    tree.delete(*tree.get_children())
    if state is None:
        for (i, j), l in cells.items():
            if j:
                l.config(text="—")
        summary.config(text="")
        return
    data, owned = state
    names = data["names"]
    routes = data["paths"]
    summary.config(
        text=f"{sum(bool(n) for n in owned)}/30 obtidos  •  {owned.count(0)} faltam"
        if owned is not None
        else "Inventário indisponível"
    )
    for j, p in enumerate(routes, 1):
        cells[0, j].config(
            text=f"{paths[j - 1]}   •   {p['c']} giros\nSeed {p['seed']}", fg=gold
        )
        for i, k in enumerate(p["d"][p["c"] : p["c"] + 10], 1):
            tier = next(t for t, pool in enumerate(data["pools"]) if k in pool)
            cells[i, j].config(
                text=("● " if owned and owned[k] else "") + names[k],
                fg=[fg, "#8cc9fc", "#d8acff", gold][tier],
            )
    for k in sorted(range(30), key=lambda i: names[i]):
        if norm(query.get().strip()) not in norm(names[k]):
            continue
        n = owned[k] if owned is not None else None
        if choice.current() and (n is None or bool(n) != (choice.current() == 1)):
            continue
        pos = [p["d"].index(k, p["c"]) - p["c"] + 1 for p in routes]
        tree.insert(
            "",
            "end",
            values=[names[k], "—" if n is None else f"Possui × {n}" if n else "Falta"]
            + [("★ " if x == min(pos) else "") + str(x) for x in pos],
            tags=("yes" if n else "no",),
        )
    hint.config(
        text="Posição a partir do próximo giro.  ★ indica o caminho mais curto."
        if tree.get_children()
        else "Nenhum resultado para esta pesquisa."
    )


choice.bind("<<ComboboxSelected>>", render)
entry.bind("<Return>", render)
query.trace_add("write", render)


def tick():
    global state
    while not events.empty():
        msg = events.get()
        if isinstance(msg, str):
            status.config(text=msg, fg=gold)
            state = None
            render()
        else:
            status.config(text="● Ao vivo   " + time.strftime("%H:%M:%S"), fg=green)
            if state != msg:
                state = msg
                render()
            if test and state[1] is not None:
                n = len(tree.get_children())
                choice.current(1)
                render()
                yes = len(tree.get_children())
                choice.current(2)
                render()
                no = len(tree.get_children())
                choice.current(0)
                query.set("striker")
                log.write_text(
                    str(
                        (
                            n,
                            yes,
                            no,
                            tree.item(tree.get_children()[0], "values"),
                            sum(state[1]),
                            cells[1, 1].cget("text"),
                        )
                    ),
                    encoding="utf8",
                )
                root.destroy()
                return
    root.after(150, tick)


threading.Thread(target=worker, daemon=True).start()
if test:
    root.after(18000, root.destroy)
tick()
root.mainloop()
