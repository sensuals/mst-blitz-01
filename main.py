import os

_TRANS = bytes.maketrans(b" \n\r\t", b",,,,")


def parse(data):
    if len(data) >= 8192:
        from _json import make_scanner

        class Ctx:
            object_hook = None
            parse_int = int
            parse_float = float
            object_pairs_hook = None
            strict = True

            def parse_constant(self, x):
                return float(x)

        ctx = Ctx()
        ctx.memo = {}
        scan = make_scanner(ctx)
        body = data.rstrip().translate(_TRANS).decode()
        return scan("[" + body + "]", 0)[0]
    return list(map(int, data.split()))


def solve(a):
    n = a[0]
    m = a[1]
    if n <= 1:
        return 0
    if m < n - 1:
        return -1
    end = 2 + 3 * m
    us = a[2:end:3]
    vs = a[3:end:3]
    ws = a[4:end:3]
    if n <= 800 and m >= 20 * n:
        INF = 1 << 63
        mat = [[INF] * n for _ in range(n)]
        for i in range(m):
            u = us[i]
            v = vs[i]
            if u == v:
                continue
            w = ws[i]
            if w < mat[u][v]:
                mat[u][v] = w
                mat[v][u] = w
        dist = [INF] * n
        dist[0] = 0
        used = bytearray(n)
        total = 0
        getd = dist.__getitem__
        for _ in range(n):
            u = min((x for x in range(n) if not used[x]), key=getd, default=-1)
            if u < 0 or dist[u] >= INF:
                return -1
            used[u] = 1
            total += dist[u]
            row = mat[u]
            for x in range(n):
                if not used[x] and row[x] < dist[x]:
                    dist[x] = row[x]
        return total
    if m <= 3 * n:
        seen = set(us)
        seen.update(vs)
        if len(seen) < n:
            return -1
    if m == n - 1:
        parent = list(range(n))
        size = [1] * n
        merges = 0
        for i in range(m):
            u = us[i]
            v = vs[i]
            if u == v:
                continue
            ru = parent[u]
            if ru != u:
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                parent[u] = ru
            rv = parent[v]
            if rv != v:
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                parent[v] = rv
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                merges += 1
        return sum(ws) if merges == n - 1 else -1
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    getw = ws.__getitem__
    use_label = m > 4 * n
    comp = list(range(n)) if use_label else None
    members = [[i] for i in range(n)] if use_label else None

    def sweep(idx, us=us, vs=vs, ws=ws, parent=parent, size=size,
              comp=comp, members=members, need=need):
        nonlocal total, taken
        if use_label:
            for i in idx:
                u = us[i]
                v = vs[i]
                cu = comp[u]
                cv = comp[v]
                if cu != cv:
                    mu = members[cu]
                    mv = members[cv]
                    if len(mu) < len(mv):
                        cu, cv = cv, cu
                        mu, mv = mv, mu
                    for x in mv:
                        comp[x] = cu
                    mu.extend(mv)
                    members[cv] = None
                    total += ws[i]
                    taken += 1
                    if taken == need:
                        return True
            return False
        for i in idx:
            u = us[i]
            v = vs[i]
            if u == v:
                continue
            ru = parent[u]
            if ru != u:
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                parent[u] = ru
            rv = parent[v]
            if rv != v:
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                parent[v] = rv
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += ws[i]
                taken += 1
                if taken == need:
                    return True
        return False

    if m > 6 * n:
        stride = m // (16 * n)
        if stride < 1:
            stride = 1
        sample = ws[::stride]
        sample.sort()
        q = (8 * n * len(sample)) // m
        if q >= len(sample):
            q = len(sample) - 1
        thr = sample[q]
        lo = [i for i in range(m) if ws[i] <= thr]
        hi = [i for i in range(m) if ws[i] > thr]
        lo.sort(key=getw)
        if sweep(lo):
            return total
        hi.sort(key=getw)
        if sweep(hi):
            return total
        return -1
    idx = sorted(range(m), key=getw)
    if sweep(idx):
        return total
    return -1


def run_file(in_path, out_path):
    fd = os.open(in_path, os.O_RDONLY)
    chunks = []
    while True:
        chunk = os.read(fd, 1 << 22)
        if not chunk:
            break
        chunks.append(chunk)
    os.close(fd)
    data = b"".join(chunks)
    head = data[:64].split()
    if len(head) >= 2:
        n = int(head[0])
        m = int(head[1])
        if n > 1 and m < n - 1:
            fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
            os.write(fd, b"-1\n")
            os.close(fd)
            return
    a = parse(data)
    ans = solve(a) if a else -1
    fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, (str(ans) + "\n").encode())
    os.close(fd)


def main():
    import gc

    gc.disable()
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(in_dir):
        os._exit(0)
    for name in sorted(os.listdir(in_dir)):
        if name.endswith(".in"):
            run_file(os.path.join(in_dir, name),
                     os.path.join(out_dir, name[:-3] + ".out"))
    os._exit(0)


if __name__ == "__main__":
    main()
