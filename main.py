import os


def _write(out_name, out_bytes):
    fd = os.open('/output/' + out_name, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, out_bytes)
    os.close(fd)


def _solve(data, out_name):
    INF = 1 << 62
    use_json = False
    if len(data) >= 400000:
        head = data[:8192]
        toks = head.count(b' ') + head.count(b'\n')
        use_json = toks > 0 and len(data) * toks >= 573440000
    if use_json:
        import json
        tbl = bytes.maketrans(b" \n", b",,")
        t = data.translate(tbl)
        if t.endswith(b","):
            nums = json.loads(b"[" + t + b"0]")
        else:
            nums = json.loads(b"[" + t + b"]")
    else:
        nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    if m == 0:
        ans = ['0' if s == t else '-1' for s, t in zip(nums[3::2], nums[4::2])]
        _write(out_name, ("\n".join(ans) + "\n").encode())
        return
    import gc
    from heapq import heappush, heappop
    gc.disable()
    shift = max(1, (n - 1).bit_length())
    mask = (1 << shift) - 1
    qs = max(1, (q - 1).bit_length())
    qmask = (1 << qs) - 1
    end = 3 + 3 * m
    ws = nums[5:end:3]
    wmax = max(ws)
    use_dial = wmax <= 32768
    ans = ['-1'] * q
    bysrc = [None] * n
    srcs = []
    pair_ans = None
    pairs = None
    dedup = False
    if q > 20000:
        sample = [(s << shift) | t for s, t in zip(nums[end:end + 8000:2], nums[end + 1:end + 8001:2])]
        if len(set(sample)) * 4 < len(sample):
            pairs = [(s << shift) | t for s, t in zip(nums[end::2], nums[end + 1::2])]
            uniq = set(pairs)
            if len(uniq) * 4 < q:
                dedup = True
                pair_ans = {}
                for p in uniq:
                    s = p >> shift
                    tt = p & mask
                    if s == tt:
                        pair_ans[p] = 0
                    else:
                        lst = bysrc[s]
                        if lst is None:
                            bysrc[s] = [tt]
                            srcs.append(s)
                        else:
                            lst.append(tt)
            else:
                pairs = None
    if not dedup:
        for qi, (s, tt) in enumerate(zip(nums[end::2], nums[end + 1::2])):
            if s == tt:
                ans[qi] = '0'
            else:
                lst = bysrc[s]
                p = (tt << qs) | qi
                if lst is None:
                    bysrc[s] = [p]
                    srcs.append(s)
                else:
                    lst.append(p)
    touched_mode = n * len(srcs) > 1000000
    adj = [[] for _ in range(n)]
    if use_dial or touched_mode:
        for u, v, w in zip(nums[3:end:3], nums[4:end:3], ws):
            adj[u].append((w << shift) | v)
    else:
        indeg = [0] * n
        for u, v, w in zip(nums[3:end:3], nums[4:end:3], ws):
            adj[u].append((w << shift) | v)
            indeg[v] += 1
        cnt = 0
        for iv, au in zip(indeg, adj):
            if iv == 1 and au:
                cnt += 1
        walk_mode = cnt * 20 >= n * 7
        if walk_mode:
            nxt = [au[0] if len(au) == 1 else -1 for au in adj]
    istarget = bytearray(n)
    dist = [INF] * n
    push = heappush
    pop = heappop
    if use_dial:
        size = wmax + 1
        buckets = [[] for _ in range(size)]
        dial_step = size <= 65 and sum(ws) <= 4 * m
    elif touched_mode:
        stamp = [0] * n
        sit = 0
    for s in srcs:
        if not adj[s]:
            continue
        if dedup:
            targets = bysrc[s]
            for tt in targets:
                istarget[tt] = 1
        else:
            lst = bysrc[s]
            if len(lst) == 1:
                tt = lst[0] >> qs
                targets = [tt]
                istarget[tt] = 1
            else:
                targets = []
                for p in lst:
                    tt = p >> qs
                    if not istarget[tt]:
                        istarget[tt] = 1
                        targets.append(tt)
        remaining = len(targets)
        if use_dial and dial_step:
            if touched_mode:
                touched = [s]
            else:
                dist = [INF] * n
                touched = None
            dist[s] = 0
            buckets[0].append(s)
            cur = 0
            bi = 0
            while True:
                b = buckets[bi]
                while b:
                    v = b.pop()
                    if dist[v] == cur:
                        if istarget[v]:
                            istarget[v] = 0
                            remaining -= 1
                            if remaining == 0:
                                break
                        for e in adj[v]:
                            to = e & mask
                            w = e >> shift
                            nd = cur + w
                            dt = dist[to]
                            if nd < dt:
                                if dt == INF and touched is not None:
                                    touched.append(to)
                                dist[to] = nd
                                nb = bi + w
                                if nb >= size:
                                    nb -= size
                                buckets[nb].append(to)
                if remaining == 0:
                    break
                steps = 0
                while steps < size:
                    bi += 1
                    cur += 1
                    if bi == size:
                        bi = 0
                    steps += 1
                    if buckets[bi]:
                        break
                if steps == size:
                    break
            for b in buckets:
                b.clear()
        elif use_dial:
            if touched_mode:
                touched = [s]
            else:
                dist = [INF] * n
                touched = None
            dist[s] = 0
            buckets[0].append(s)
            used = [0]
            cur = 0
            bi = 0
            active = []
            while True:
                b = buckets[bi]
                while b:
                    v = b.pop()
                    if dist[v] == cur:
                        if istarget[v]:
                            istarget[v] = 0
                            remaining -= 1
                            if remaining == 0:
                                break
                        for e in adj[v]:
                            to = e & mask
                            w = e >> shift
                            nd = cur + w
                            dt = dist[to]
                            if nd < dt:
                                if dt == INF and touched is not None:
                                    touched.append(to)
                                dist[to] = nd
                                nb = bi + w
                                if nb >= size:
                                    nb -= size
                                bb = buckets[nb]
                                if not bb:
                                    used.append(nb)
                                    if nd > cur:
                                        push(active, nd)
                                bb.append(to)
                if remaining == 0:
                    break
                nxt_cur = None
                while active:
                    nd0 = pop(active)
                    if nd0 > cur:
                        nxt_cur = nd0
                        break
                if nxt_cur is None:
                    break
                cur = nxt_cur
                bi = cur % size
            for nb in used:
                buckets[nb].clear()
        elif touched_mode:
            sit += 1
            stamp[s] = sit
            dist[s] = 0
            h = [s]
            while h:
                key = pop(h)
                v = key & mask
                d = key >> shift
                if d != dist[v]:
                    continue
                if istarget[v]:
                    istarget[v] = 0
                    remaining -= 1
                    if remaining == 0:
                        break
                for e in adj[v]:
                    to = e & mask
                    nd = d + (e >> shift)
                    if stamp[to] != sit or nd < dist[to]:
                        stamp[to] = sit
                        dist[to] = nd
                        push(h, (nd << shift) | to)
        elif walk_mode:
            dist = [INF] * n
            dist[s] = 0
            h = [s]
            stack = []
            done = False
            while h and not done:
                key = pop(h)
                v = key & mask
                d = key >> shift
                if d != dist[v]:
                    continue
                while True:
                    if istarget[v]:
                        istarget[v] = 0
                        remaining -= 1
                        if remaining == 0:
                            done = True
                            break
                    e = nxt[v]
                    if e >= 0:
                        to = e & mask
                        nd = d + (e >> shift)
                        if nd < dist[to]:
                            dist[to] = nd
                            if indeg[to] == 1:
                                v = to
                                d = nd
                                continue
                            push(h, (nd << shift) | to)
                    else:
                        for e in adj[v]:
                            to = e & mask
                            nd = d + (e >> shift)
                            if nd < dist[to]:
                                dist[to] = nd
                                if indeg[to] == 1:
                                    stack.append(to)
                                else:
                                    push(h, (nd << shift) | to)
                    if stack:
                        v = stack.pop()
                        d = dist[v]
                        continue
                    break
        else:
            dist = [INF] * n
            dist[s] = 0
            h = [s]
            while h:
                key = pop(h)
                v = key & mask
                d = key >> shift
                if d != dist[v]:
                    continue
                if istarget[v]:
                    istarget[v] = 0
                    remaining -= 1
                    if remaining == 0:
                        break
                for e in adj[v]:
                    to = e & mask
                    nd = d + (e >> shift)
                    if nd < dist[to]:
                        dist[to] = nd
                        push(h, (nd << shift) | to)
        if use_dial:
            if dedup:
                base = s << shift
                for tt in targets:
                    d = dist[tt]
                    pair_ans[base | tt] = d if d != INF else -1
            else:
                if len(lst) >= 8:
                    cache = {tt: str(dist[tt]) for tt in targets if dist[tt] != INF}
                    cget = cache.get
                    for p in lst:
                        sv = cget(p >> qs)
                        if sv is not None:
                            ans[p & qmask] = sv
                else:
                    for p in lst:
                        d = dist[p >> qs]
                        if d != INF:
                            ans[p & qmask] = str(d)
            if touched is not None:
                for v in touched:
                    dist[v] = INF
        elif touched_mode:
            if dedup:
                base = s << shift
                for tt in targets:
                    pair_ans[base | tt] = dist[tt] if stamp[tt] == sit else -1
            else:
                if len(lst) >= 8:
                    cache = {tt: str(dist[tt]) for tt in targets if stamp[tt] == sit}
                    cget = cache.get
                    for p in lst:
                        sv = cget(p >> qs)
                        if sv is not None:
                            ans[p & qmask] = sv
                else:
                    for p in lst:
                        tt = p >> qs
                        if stamp[tt] == sit:
                            ans[p & qmask] = str(dist[tt])
        elif dedup:
            base = s << shift
            for tt in targets:
                d = dist[tt]
                pair_ans[base | tt] = d if d != INF else -1
        else:
            if len(lst) >= 8:
                cache = {tt: str(dist[tt]) for tt in targets if dist[tt] != INF}
                cget = cache.get
                for p in lst:
                    sv = cget(p >> qs)
                    if sv is not None:
                        ans[p & qmask] = sv
            else:
                for p in lst:
                    d = dist[p >> qs]
                    if d != INF:
                        ans[p & qmask] = str(d)
        for tt in targets:
            istarget[tt] = 0
    if dedup:
        pair_str = {p: str(v) for p, v in pair_ans.items()}
        out = ("\n".join(pair_str.get(p, '-1') for p in pairs) + "\n").encode()
    else:
        out = ("\n".join(ans) + "\n").encode()
    _write(out_name, out)


def _main():
    name = os.listdir('/input')[0]
    fd = os.open('/input/' + name, os.O_RDONLY)
    parts = []
    while True:
        chunk = os.read(fd, 1 << 20)
        if not chunk:
            break
        parts.append(chunk)
    os.close(fd)
    data = parts[0] if len(parts) == 1 else b''.join(parts)
    out_name = name[:-2] + 'out' if name.endswith('.in') else name + '.out'
    _solve(data, out_name)
    os._exit(0)


_main()
