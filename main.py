# Exact shortest-path solver (Python 3.13): Dijkstra grouped by source
# and then by target; a run stops as soon as every target of its source
# has settled.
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
    j = 3
    for _ in range(m):
        u = a[j]
        v = a[j + 1]
        w = a[j + 2]
        j += 3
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
    # one Dijkstra run per distinct source
    for s, targets in by_src.items():
        same = targets.pop(s, None)
        if same is not None:
            for qi in same:
                ans[qi] = 0
            if not targets:
                continue
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        rem = len(targets)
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
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
    os.makedirs(out, exist_ok=True)
    oname = name[:-2] + 'out' if name.endswith('.in') else name + '.out'
    with open(out + oname, 'w') as f:
        f.write('\n'.join(map(str, ans)) + '\n')


if __name__ == '__main__':
    main()
