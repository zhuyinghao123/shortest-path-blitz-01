import os
from heapq import heappush, heappop

INF = 1 << 62


def main():
    inp = os.environ.get('MAKEFUN_INPUT_DIR', '/input') + '/'
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output') + '/'
    name = os.listdir(inp)[0]
    data = open(inp + name, 'rb').read().split()
    a = list(map(int, data))
    n = a[0]
    m = a[1]
    q = a[2]
    adj = [[] for _ in range(n)]
    maxw = 0
    j = 3
    for _ in range(m):
        u = a[j]
        v = a[j + 1]
        w = a[j + 2]
        j += 3
        if w > maxw:
            maxw = w
        adj[u].append((v, w))
    # group queries by source, then by target
    by_src = {}
    for qi in range(q):
        s = a[j]
        t = a[j + 1]
        j += 2
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)
    ans = [-1] * q
    if m == 0:
        # no edges: only s == t queries are reachable
        for s, targets in by_src.items():
            hit = targets.get(s)
            if hit is not None:
                for qi in hit:
                    ans[qi] = 0
        os.makedirs(out, exist_ok=True)
        oname = name[:-2] + 'out' if name.endswith('.in') else name + '.out'
        with open(out + oname, 'w') as f:
            f.write('\n'.join(map(str, ans)) + '\n')
        return
    use_dial = maxw <= 2
    # token-based dist reuse pays only when there are many sources:
    # it avoids one [INF]*n allocation per source, at the cost of one
    # extra check per relaxation.
    many_src = len(by_src) >= 30
    dist = [0] * n if many_src else None
    seen = [0] * n if many_src else None
    tok = 0
    for s, targets in by_src.items():
        same = targets.pop(s, None)
        if same is not None:
            for qi in same:
                ans[qi] = 0
            if not targets:
                continue
        rem = len(targets)
        if many_src:
            tok += 1
            seen[s] = tok
            dist[s] = 0
        else:
            dist = [INF] * n
            dist[s] = 0
        if use_dial:
            # Dial's algorithm: integer weights 0..2, circular buckets of 3.
            bk = [[], [], []]
            bk[0].append(s)
            cur = 0
            while rem > 0:
                b = bk[cur % 3]
                while b:
                    u = b.pop()
                    if dist[u] != cur:
                        continue
                    hit = targets.pop(u, None)
                    if hit is not None:
                        for qi in hit:
                            ans[qi] = cur
                        rem -= 1
                        if rem == 0:
                            break
                    for v, w in adj[u]:
                        nd = cur + w
                        if many_src:
                            if seen[v] != tok:
                                seen[v] = tok
                                dist[v] = nd
                                bk[nd % 3].append(v)
                            elif nd < dist[v]:
                                dist[v] = nd
                                bk[nd % 3].append(v)
                        elif nd < dist[v]:
                            dist[v] = nd
                            bk[nd % 3].append(v)
                if rem == 0:
                    break
                cur += 1
                if not bk[0] and not bk[1] and not bk[2]:
                    break
        else:
            heap = [(0, s)]
            push = heappush
            pop = heappop
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                hit = targets.pop(u, None)
                if hit is not None:
                    for qi in hit:
                        ans[qi] = d
                    rem -= 1
                    if rem == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if many_src:
                        if seen[v] != tok:
                            seen[v] = tok
                            dist[v] = nd
                            push(heap, (nd, v))
                        elif nd < dist[v]:
                            dist[v] = nd
                            push(heap, (nd, v))
                    elif nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd, v))
    os.makedirs(out, exist_ok=True)
    oname = name[:-2] + 'out' if name.endswith('.in') else name + '.out'
    with open(out + oname, 'w') as f:
        f.write('\n'.join(map(str, ans)) + '\n')


if __name__ == '__main__':
    main()
