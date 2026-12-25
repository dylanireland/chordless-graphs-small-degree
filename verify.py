#!/usr/bin/env python3
"""Checks for the paper "Independent vertices of small degree in chordless graphs".

A graph is chordless if no cycle in it has a chord. a(H) is the largest number of pairwise nonadjacent vertices of H
that have degree at most 2 in H. This program works with these definitions: it lists all cycles and looks for chords,
and it finds a(H) by trying all possibilities.

1. The counterexamples in examples.json, two graphs with 38 vertices and nine with 37: they are connected and chordless,
   a = 6 is less than n/6, and no two of them are isomorphic.
2. Theorem 2(a) for all chordless graphs with at most 9 vertices, connected or not, and for all connected chordless
   graphs with at most N vertices. The smallest values of a are those of Theorem 2.
3. The formula in Lemma 9 for the same connected graphs, and the signs of its terms in the proof of Lemma 10.
4. Theorem 2(b): the graphs of Section 2 for n = 4, ..., 60, and the list of all n for which (n+10)/8, rounded up, is
   less than n/6.
5. Corollary 4 for t = 3, 4, 5: the graphs with 8t - 18 vertices.

    python3 verify.py [N]        N is 10 if it is not given, 11 takes some minutes

Python 3.8 or later, no packages. The last line is CONFIRMED, or the program stops with an error.
"""
import json
import os
import sys
from itertools import combinations

# Numbers of chordless graphs with n = 1, 2, ... vertices up to isomorphism. A separate program found the same numbers in
# the lists of all graphs that the program geng makes. It is not part of the paper.
ALL = [1, 2, 4, 9, 21, 56, 158, 493, 1658]
CONNECTED = [1, 1, 2, 4, 10, 27, 82, 270, 965, 3634]


def check(condition, *what):
    if not condition:
        raise SystemExit('ERROR: ' + ' '.join(map(str, what)))


# A graph is a list adj: adj[v] is the set of the neighbors of v.

def graph(n, edges):
    adj = [set() for _ in range(n)]
    for v, w in edges:
        check(0 <= v < n and 0 <= w < n and v != w and w not in adj[v], 'this is not a simple graph:', n, edges)
        adj[v].add(w)
        adj[w].add(v)
    return adj


def connected(adj):
    seen, todo = {0}, [0]
    while todo:
        new = adj[todo.pop()] - seen
        seen |= new
        todo += new
    return len(seen) == len(adj)


def cycles(adj, starts=None):
    """Every cycle once, as the list of its vertices in their order. The first one is the smallest; it is taken from starts."""
    for s in range(len(adj)) if starts is None else starts:
        path, used, todo = [s], {s}, [iter(adj[s])]
        while todo:
            for w in todo[-1]:
                if w == s and len(path) > 2 and path[1] < path[-1]:
                    yield path
                elif w > s and w not in used:
                    path.append(w)
                    used.add(w)
                    todo.append(iter(adj[w]))
                    break
            else:
                todo.pop()
                used.discard(path.pop())


def has_chord(adj, cycle):
    """Are there two adjacent vertices of the cycle that are not neighbors on it?"""
    place = {v: i for i, v in enumerate(cycle)}
    return any(w in place and (place[w] - place[v]) % len(cycle) not in (1, len(cycle) - 1) for v in cycle for w in adj[v])


def chordless(adj, starts=None):
    return not any(has_chord(adj, c) for c in cycles(adj, starts))


def independent(adj, S):
    """The largest number of pairwise nonadjacent vertices in the set S."""
    if not S:
        return 0
    v = min(S)
    rest = S - {v}
    if not adj[v] & rest:
        return 1 + independent(adj, rest)
    return max(1 + independent(adj, rest - adj[v]), independent(adj, rest))


def a(adj):
    return independent(adj, {v for v in range(len(adj)) if len(adj[v]) <= 2})


# Isomorphism

def refine(adj, color):
    """Split the color classes by the colors of the neighbors until nothing changes. The new colors are 0, 1, 2, ..."""
    classes = len(set(color))
    while True:
        kind = [(color[v], tuple(sorted(color[w] for w in adj[v]))) for v in range(len(adj))]
        number = {x: i for i, x in enumerate(sorted(set(kind)))}
        color = [number[x] for x in kind]
        if len(number) == classes:
            return color
        classes = len(number)


def canonical(adj):
    """A code that is the same for two graphs if and only if they are isomorphic."""
    n, best = len(adj), None
    todo = [[0] * n]
    while todo:
        color = refine(adj, todo.pop())
        cells = [[] for _ in range(n)]
        for v in range(n):
            cells[color[v]].append(v)
        cell = next((c for c in cells if len(c) > 1), None)
        if cell is None:                    # all colors are different: they are a numbering of the vertices
            code = sorted((color[v], color[w]) for v in range(n) for w in adj[v] if color[v] < color[w])
            if best is None or code < best:
                best = code
            continue
        first = []
        for v in cell:                      # single out one vertex; of twins, which can be exchanged, only one is needed
            if all(adj[v] - {w} != adj[w] - {v} for w in first):
                first.append(v)
                todo.append([2 * c + (w != v) for w, c in enumerate(color)])
    return n, tuple(best)


def profile(adj):
    """The same for isomorphic graphs: for every vertex the distances to all vertices together with their degrees."""
    rows = []
    for s in range(len(adj)):
        dist, todo = {s: 0}, [s]
        for v in todo:
            for w in adj[v]:
                if w not in dist:
                    dist[w] = dist[v] + 1
                    todo.append(w)
        rows.append(sorted((d, len(adj[v])) for v, d in dist.items()))
    return sorted(rows)


# Part 1

def counterexamples():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'examples.json'), encoding='utf-8') as f:
        data = json.load(f)
    check([g['n'] for g in data['graphs']] == [38] * 2 + [37] * 9, 'the numbers of vertices in examples.json')
    seen = []
    for g in data['graphs']:
        n, adj = g['n'], graph(g['n'], g['edges'])
        check(connected(adj), g['name'], 'is not connected')
        number = 0
        for c in cycles(adj):
            check(not has_chord(adj, c), g['name'], 'has a cycle with a chord', c)
            number += 1
        value = a(adj)
        check(value == 6 and 6 * value < n and 8 * value >= n + 10, g['name'], 'has a =', value)
        p = profile(adj)
        check(p not in seen, g['name'], 'may be isomorphic to another graph of the list')
        seen.append(p)
        print('  %d vertices, %2d edges, %2d cycles, no chord, a = %d < %d/6: %s'
              % (n, len(g['edges']), number, value, n, g['name']))


# Parts 2 and 3

def extensions(adj, smallest):
    """All chordless graphs that arise from the chordless graph adj by a new vertex, joined to at least smallest vertices.

    The new vertex gets the number 0. Only cycles through it have to be tested. A graph that has a cycle with a chord
    keeps it when edges are added, so a choice of neighbors that fails need not be continued.
    """
    new = [set()] + [{w + 1 for w in neighbors} for neighbors in adj]

    def grow(least):
        for v in range(least, len(new)):
            new[0].add(v)
            new[v].add(0)
            if chordless(new, [0]):
                yield new
                yield from grow(v + 1)
            new[0].discard(v)
            new[v].discard(0)

    if smallest == 0:
        yield new
    yield from grow(1)


def lists(N, smallest):
    """All chordless graphs with 1, ..., N vertices up to isomorphism, only the connected ones if smallest is 1.

    Every graph arises from a smaller one by a new vertex, and a connected graph from a smaller connected one.
    """
    found = [graph(1, [])]
    yield found
    for n in range(2, N + 1):
        codes = {canonical(h) for g in found for h in extensions(g, smallest)}
        found = [graph(n, edges) for _, edges in codes]
        yield found


def blocks(adj):
    """The 2-connected blocks as sets of vertices, and the bridges.

    An edge is a bridge if it lies on no cycle. Two edges lie in the same 2-connected block if they lie on a common cycle.
    """
    leader = {(v, w): (v, w) for v in range(len(adj)) for w in adj[v] if v < w}
    bridges = set(leader)

    def find(e):
        while leader[e] != e:
            e = leader[e]
        return e

    for c in cycles(adj):
        edges = [(min(e), max(e)) for e in zip(c, c[1:] + c[:1])]
        bridges.difference_update(edges)
        for e in edges:
            leader[find(e)] = find(edges[0])
    big = {}
    for e in leader:
        if e not in bridges:
            big.setdefault(find(e), set()).update(e)
    return list(big.values()), bridges


def terms(adj):
    """The terms of the formula in Lemma 9: one for every block, one for every vertex in C, and those for W."""
    vertices = range(len(adj))
    big, bridges = blocks(adj)
    b = [sum(x in B for B in big) for x in vertices]
    q = [sum(x in e for e in bridges) for x in vertices]
    C = {x for x in vertices if b[x] >= 1 and b[x] + q[x] >= 2}
    W = {x for x in vertices if b[x] == 0}
    for_blocks = [5 * len(B & C) + 8 * independent(adj, {x for x in B - C if len(adj[x] & B) == 2}) - len(B) - 10
                  for B in big]
    for_C = [6 * (b[x] - 1) + 5 * (q[x] - 1) for x in C]
    for_W = [5 * q[x] - 11 for x in W if q[x] >= 3]
    rest = {x for x in W if q[x] <= 2}
    while rest:                             # the paths P in the proof of Lemma 10
        P = {rest.pop()}
        while True:
            new = {w for v in P for w in adj[v]} & rest
            if not new:
                break
            P |= new
            rest -= new
        for_W.append(8 * independent(adj, P) + sum(5 * q[x] - 11 for x in P))
    return for_blocks, for_C, for_W


def small_graphs(N):
    small = []
    for n, found in enumerate(lists(min(N, 9), 0), 1):
        check(len(found) == ALL[n - 1], 'number of chordless graphs with', n, 'vertices:', len(found))
        for adj in found:
            value = a(adj)
            if 8 * value < n + 10:
                small.append((n, sum(map(len, adj)) // 2, value))
            check(n < 7 or min_degree_sum(adj, 3) <= 6, 'Corollary 4 for t = 3', adj)
    check(sorted(small) == [(1, 0, 1), (2, 1, 1), (3, 3, 1)], 'exceptions:', small)
    print('  all chordless graphs with at most %d vertices: 8a < n + 10 only for K_1, K_2, K_3' % min(N, 9))
    number = 0
    for n, found in enumerate(lists(N, 1), 1):
        check(n > len(CONNECTED) or len(found) == CONNECTED[n - 1], 'number of connected graphs:', n, len(found))
        values = [a(adj) for adj in found]
        if n >= 4:
            check(8 * min(values) >= n + 10, 'Theorem 2(a) fails for n =', n)
            check(min(values) == (n + 17) // 8, 'smallest value of a for n =', n, 'is', min(values))
            print('  n = %2d: %4d connected graphs, smallest a = %d, for %2d of them'
                  % (n, len(found), min(values), values.count(min(values))))
        for adj, value in zip(found, values):
            if n >= 2:
                for_blocks, for_C, for_W = terms(adj)
                everything = for_blocks + for_C + for_W
                check(8 * value == n + 10 + sum(everything), 'the formula is wrong for', adj)
                if n >= 4 and any(len(neighbors) != 2 for neighbors in adj):
                    check(min(everything) >= 0 and 1 not in for_blocks, 'the terms are', everything, 'for', adj)
                number += 1
    print('  the formula in Lemma 9 is right for all %d connected graphs with 2 to %d vertices' % (number, N))


# Part 4

def blow_up(tree, kind):
    """The graph that arises from a tree if every vertex x is replaced by a piece. The edges of the tree stay.

    The piece is a copy of K_{2,3} (kind 'K'), a single vertex ('V'), a triangle ('T') or an edge ('E').
    """
    n, edges, free = 0, [], []
    for x in kind:
        if x == 'K':
            edges += [(n + i, n + j) for i in (0, 1) for j in (2, 3, 4)]
            free.append([n + 2, n + 3, n + 4])
            n += 5
        elif x == 'V':
            free.append([n] * 3)
            n += 1
        else:
            edges += [(n, n + 1), (n, n + 2), (n + 1, n + 2)] if x == 'T' else [(n, n + 1)]
            free.append([n])
            n += 3 if x == 'T' else 2
    edges += [(free[x].pop(), free[y].pop()) for x, y in tree]
    return graph(n, edges)


def caterpillar(k):
    """A tree with k leaves and k - 2 vertices of degree 3. The vertices 0, ..., k-3 are not leaves."""
    if k == 2:
        return [(0, 1)]
    tree = [(x, x + 1) for x in range(k - 3)]
    for leaf in range(k - 2, 2 * k - 2):
        tree.append((next(x for x in range(k - 2) if sum(x in e for e in tree) < 3), leaf))
    return tree


def example(n):
    """The graph of Section 2 with n vertices: j copies of K_{2,3} became single vertices, l triangles became edges."""
    k = (n + 17) // 8
    j, l = divmod(8 * k - 10 - n, 4)
    return blow_up(caterpillar(k), 'V' * j + 'K' * (k - 2 - j) + 'E' * l + 'T' * (k - l))


def construction(N):
    fails = []
    for n in range(4, N + 1):
        adj = example(n)
        check(len(adj) == n and connected(adj) and chordless(adj), 'construction for n =', n)
        value = a(adj)
        check(value == (n + 17) // 8, 'construction for n =', n, 'has a =', value)
        if 6 * value < n:
            fails.append(n)
    check(fails == [37, 38, 43, 44, 45, 46] + list(range(49, N + 1)), 'n/6 fails for', fails)
    print('  built and tested for n = 4, ..., %d; a < n/6 for n = 37, 38, 43, 44, 45, 46 and from 49 on' % N)


# Part 5

def min_degree_sum(adj, t):
    """The smallest sum of the degrees of t pairwise nonadjacent vertices, infinity if there are none."""
    return min((sum(len(adj[v]) for v in S) for S in combinations(range(len(adj)), t)
                if all(w not in adj[v] for v, w in combinations(S, 2))), default=float('inf'))


def degree_sums():
    for t in (3, 4, 5):
        adj = example(8 * t - 18)
        s = min_degree_sum(adj, t)
        check(len(adj) == 8 * t - 18 and chordless(adj) and s >= 2 * t + 1, 'Corollary 4 for t =', t)
        print('  t = %d: chordless graph with %d vertices, smallest degree sum of %d independent vertices: %s'
              % (t, len(adj), t, s))


if __name__ == '__main__':
    print('1. Counterexamples')
    counterexamples()
    print('2. and 3. Small graphs')
    small_graphs(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
    print('4. Construction')
    construction(60)
    print('5. Degree sums')
    degree_sums()
    print('CONFIRMED')
