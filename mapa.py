from mem import *

q = lambda a: s.unpack("Q", r(a, 8))[0]
u = lambda a: s.unpack("I", r(a, 4))[0]


def manager():
    t = b + 0x97F1DD0
    assert r(t, 8) == b"TDB\0G\0\0\0" and r(b + 0x329D180, 6) == bytes.fromhex(
        "41 b9 5d c2 1a 7f"
    ), "Versão incompatível"
    vt = q(q(t + 96) + 0x25FC6 * 72 + 64)
    for a, n in regions():
        if a > b or n < 4096:
            continue
        for x in range(a, a + n, 8388608):
            d = r(x, min(a + n - x, 8388608))
            for m in re.finditer(re.escape(s.pack("Q", vt)), d):
                z = x + m.start()
                try:
                    if (
                        u(q(z + 56) + 32) == 30
                        and u(q(z + 72) + 24) == 4
                        and u(q(z + 88) + 28) == 4
                    ):
                        return z
                except s.error:
                    pass
    raise RuntimeError("Carregue a campanha principal e tente de novo.")


def rng(seed):
    x, y, z = 0x7F1AC25D, 0, seed
    w = x ^ seed
    while True:
        yield w
        t = (x ^ (x << 11)) & 0xFFFFFFFF
        x, y, z, w = y, z, w, w ^ t ^ ((t ^ (w >> 11)) >> 8)


names = "Don José|Don Diego|Don Esteban|Don Manuel|Isabel|Maria|Dr. Salvador|Irmãs Bella|Don Pedro|Fanático com foice|Fanático com escudo|Fanático com besta|Líder fanático|Soldado com dinamite|Soldado com bastão elétrico|Soldado com martelo|J.J.|Leon com pistola|Leon com espingarda|Leon com lança-foguetes|Mercador|Ashley Graham|Luis Sera|Ada Wong|Galinha|Black Bass|Besouro-rinoceronte|Emblema Iluminados|Striker|Urso fofo".split(
    "|"
)


def read(M):
    pools = [[] for _ in range(4)]
    for i in range(30):
        a = q(q(q(M + 56) + 24) + 48 + 24 * i)
        idx, rem = divmod(u(a + 16) - 127200000, 1600)
        assert not rem and 0 <= idx < 30
        pools[u(a + 24)].append(idx)
    assert sorted(sum(pools, [])) == list(range(30))
    out = []
    for j in range(4):
        a = q(q(M + 88) + 32 + j * 8)
        seed, count = s.unpack("II", r(a + 16, 8))
        weights = s.unpack("4I", r(q(q(q(M + 72) + 16) + 32 + j * 8) + 32, 16))
        assert sum(weights) == 100 and count < 1000000
        draws = []
        seen = set()
        g = rng(seed)
        v = [next(g) for _ in range(101)]
        for i in range(count + 100000):
            roll = v[i] % 100
            tier = 3
            while roll >= weights[tier]:
                roll -= weights[tier]
                tier -= 1
            pool = pools[tier]
            item = pool[v[i + 100] % len(pool)]
            draws.append(item)
            if i >= count:
                seen.add(item)
            if i >= count + 999 and len(seen) == 30:
                break
            v.append(next(g))
        assert len(seen) == 30 and r(a + 16, 8) == s.pack("II", seed, count)
        print(
            seed,
            count,
            weights,
            [names[k] for k in draws[count : count + 3]],
            len(draws),
        )
        out.append(dict(seed=seed, c=count, d=draws))
    return dict(names=names, paths=out, pools=pools)
