#!/usr/bin/env python3
"""Second check for the paper "Independent vertices of small degree in chordless graphs".

This program shares no code with verify.py. It puts graphs together from their blocks and so reaches larger graphs.
a(H) is the largest number of independent vertices of degree at most 2 of H, and a_u(H) is the same number if the vertex
u is left out.

1. All 2-connected chordless graphs with at most M vertices: Theorem 6 (Plummer), Lemma 7, and Lemma 8 for all sets X.
2. The smallest a(H) for n = 4, ..., 60 among all connected chordless graphs whose blocks have at most M vertices.
3. A complete list of the connected chordless graphs with a(H) <= A. Proposition 3 for k = A.
4. Proposition 3 for k = 3, ..., 7: how many graphs there are, for k = 6 two with 38 vertices and nine with 37.
5. The numbers in the proof of Corollary 5.

    python3 second_check.py          M = 10 and A = 3, a few seconds
    python3 second_check.py 4        M = 12 and A = 4, about a minute

Python 3.8 or later, no packages. The last line is CONFIRMED, or the program stops with an error.
"""
import sys
from itertools import combinations, product

INFINITY = 10 ** 9


def require(condition, *what):
    if not condition:
        raise SystemExit('ERROR: ' + ' '.join(map(str, what)))


# A graph is a list g of whole numbers: bit w of g[v] is 1 if v and w are adjacent.

def bits(mask):
    while mask:
        yield (mask & -mask).bit_length() - 1
        mask &= mask - 1


def size(mask):
    return bin(mask).count('1')


def union(masks):
    total = 0
    for mask in masks:
        total |= mask
    return total


def join(g, v, w):
    g[v] |= 1 << w
    g[w] |= 1 << v


def low(g):
    return union(1 << v for v in range(len(g)) if size(g[v]) <= 2)


def independent(g, mask):
    """The largest number of independent vertices in the mask."""
    if not mask:
        return 0
    v = (mask & -mask).bit_length() - 1
    mask &= mask - 1
    best = 1 + independent(g, mask & ~g[v])
    return max(best, independent(g, mask)) if mask & g[v] else best


# Isomorphism: colors that isomorphic graphs share, and then a search for an isomorphism

def refined(g, color):
    """Mix the color of every vertex with the colors of its neighbors until the number of colors does not grow."""
    classes = 0
    while len(set(color)) > classes:
        classes = len(set(color))
        color = [hash((color[v], tuple(sorted(color[w] for w in bits(g[v]))))) for v in range(len(g))]
    return color


def isomorphic(g, cg, h, ch):
    """For connected graphs g and h: is there an isomorphism that respects the colors?"""
    order = [min(range(len(g)), key=lambda v: (cg.count(cg[v]), v))]
    for v in order:
        order += [w for w in bits(g[v]) if w not in order]
    image = {}

    def go(place, used):
        if place == len(order):
            return True
        v = order[place]
        need = union(1 << image[w] for w in bits(g[v]) if w in image)
        for w in range(len(h)):
            if not used >> w & 1 and ch[w] == cg[v] and h[w] & used == need:
                image[v] = w
                if go(place + 1, used | 1 << w):
                    return True
                del image[v]
        return False

    return go(0, 0)


class Collection:
    """Connected graphs, no two of them isomorphic. An isomorphism has to respect the marks, whole numbers at the vertices."""

    def __init__(self):
        self.graphs, self.table = [], {}

    def add(self, g, marks=None):
        """Add g if it is new. Is it new?"""
        color = refined(g, marks or [0] * len(g))
        others = self.table.setdefault((len(g), tuple(sorted(color))), [])
        if any(isomorphic(g, color, h, c) for h, c in others):
            return False
        others.append((g, color))
        self.graphs.append(g)
        return True


# Part 1: 2-connected chordless graphs

def separated(g, x, y, z):
    """Is there no path from x to y without the vertex z and without the edge xy?"""
    seen = 1 << x | 1 << z
    front = g[x] & ~seen & ~(1 << y)
    while front:
        seen |= front
        front = union(g[v] for v in bits(front))
        if front >> y & 1:
            return False
        front &= ~seen
    return True


def is_chordless_block(g):
    """For a 2-connected graph: it is chordless if and only if no edge can be deleted such that it stays 2-connected."""
    return all(any(separated(g, x, y, z) for z in range(len(g)) if z not in (x, y))
               for x in range(len(g)) for y in bits(g[x]) if x < y)


def two_connected(M):
    """blocks[m] is the list of all 2-connected chordless graphs with m vertices.

    Every 2-connected graph that is not a cycle arises from a smaller 2-connected graph by a new path between two of its
    vertices. In a chordless graph this path has inner vertices.
    """
    blocks = {}
    for m in range(3, M + 1):
        found = Collection()
        cycle = [0] * m
        for v in range(m):
            join(cycle, v, (v + 1) % m)
        found.add(cycle)
        for k in range(3, m):
            for g in blocks[k]:
                for x, y in combinations(range(k), 2):
                    h = g + [0] * (m - k)
                    chain = [x, *range(k, m), y]
                    for v, w in zip(chain, chain[1:]):
                        join(h, v, w)
                    if is_chordless_block(h):
                        found.add(h)
        blocks[m] = found.graphs
    return blocks


def components(g, mask):
    count = 0
    while mask:
        part = front = mask & -mask
        while front:
            front = union(g[v] for v in bits(front)) & mask & ~part
            part |= front
        mask &= ~part
        count += 1
    return count


def edges_inside(g, mask):
    return sum(size(g[v] & mask) for v in bits(mask)) // 2


def subsets_table(g, D):
    """For every subset S of D the largest number of independent vertices in S."""
    best, S = {0: 0}, 0
    while S != D:
        S = (S - D) & D                                            # the next subset of D
        v, rest = (S & -S).bit_length() - 1, S & (S - 1)
        best[S] = max(best[rest], 1 + best[rest & ~g[v]])
    return best


def check_blocks(blocks):
    """Theorem 6, Lemma 7 and Lemma 8. Returns the number of pairs (B, X) in Lemma 8."""
    number, equal = 0, set()
    for m in blocks:
        for g in blocks[m]:
            D = low(g)
            N = (1 << m) - 1 & ~D
            if N:
                r, c = components(g, N), components(g, D)
                require(edges_inside(g, N) == size(N) - r and r >= 2, 'Theorem 6 fails for', g)
                require(size(N) >= 2 and edges_inside(g, D) == size(D) - c and 2 * c >= size(N) + 4, 'Lemma 7 fails for', g)
            best = subsets_table(g, D)
            for X in range(0 if N else 1, 1 << m):
                z = 5 * size(X) + 8 * best[D & ~X] - m
                require(z >= 10 and z != 11, 'Lemma 8 fails for', g, X)
                if z == 10:
                    equal.add((m, size(N), size(X), X & ~D))
                number += 1
    require(equal == {(3, 0, 1, 0), (5, 2, 3, 0)}, 'equality in Lemma 8:', equal)
    return number


# Part 2: the smallest a(H)

def smallest(blocks, last):
    """The smallest a(H) for n = 3, ..., last among the connected chordless graphs with the blocks in the list.

    For graphs K with a root x: F[n] is the smallest a_x(K) if x has degree at least 2 and K has n vertices, and P[l][n]
    if x has only one neighbor v. Here l = 1 means that a_x(K) becomes smaller by 1 if v must not be used, and l = 0
    means that it stays the same. R[m][s] is the smallest number of independent vertices of degree 2 of a block with m
    vertices if a root and s other vertices, where smaller graphs hang, are left out.
    """
    R = {}
    for m in blocks:
        R[m] = [INFINITY] * m
        for g in blocks[m]:
            D = low(g)
            best = subsets_table(g, D)
            for Y in range(1, 1 << m):                             # the root and the s other vertices
                R[m][size(Y) - 1] = min(R[m][size(Y) - 1], best[D & ~Y])
    F, P = [INFINITY] * (last + 1), [[INFINITY] * (last + 1) for _ in range(2)]
    G = [INFINITY] * (last + 1)                                    # all rooted graphs
    P[1][2] = G[2] = 1
    M = max(blocks)
    hang = [[INFINITY] * (last + 1) for _ in range(M)]             # hang[s][w]: s graphs at s vertices, w new vertices
    hang[0][0] = 0
    result = {}
    for n in range(3, last + 1):
        w = n - 2                                                  # G is known up to n - 1
        for s in range(1, M):
            hang[s][w] = min(G[k + 1] + hang[s - 1][w - k] for k in range(1, w + 1))
        P[0][n], P[1][n] = min(P[1][n - 1], F[n - 1]), 1 + P[0][n - 1]
        F[n] = min([R[m][s] + hang[s][n - m] for m in blocks if m <= n for s in range(m)]
                   + [G[k] + G[n + 1 - k] for k in range(2, n)])
        G[n] = min(F[n], P[0][n], P[1][n])
        whole = [independent(g, low(g)) for g in blocks.get(n, [])]
        for k in range(2, n):                                      # two rooted graphs with a common root
            j = n + 1 - k
            whole += [F[k] + G[j], P[0][k] + P[0][j] + 1, P[0][k] + P[1][j], P[1][k] + P[1][j]]
        result[n] = min(whole)
    return result


# Part 3: complete lists

def glued(g, places):
    """g with rooted graphs attached: places is a list of pairs (v, k), and the root 0 of k is put on the vertex v of g."""
    h = list(g)
    for v, k in places:
        name = [v] + [len(h) + i for i in range(len(k) - 1)]
        h += [0] * (len(k) - 1)
        for x in range(len(k)):
            for y in bits(k[x] >> x << x):
                join(h, name[x], name[y])
    return h


def sums(total, parts):
    """All ways to write total as an ordered sum of the given number of positive whole numbers."""
    if parts == 0:
        if total == 0:
            yield ()
        return
    for first in range(1, total - parts + 2):
        for rest in sums(total - first, parts - 1):
            yield (first, *rest)


def block_places(blocks, A):
    """Every 2-connected chordless graph with a root, here vertex 0, and a set X of other vertices, up to isomorphism.

    The third entry is the largest number i of independent vertices of degree 2 if the root and X are left out. Only
    triples with i + |X| <= A are needed.
    """
    seen, places = Collection(), []
    for m in blocks:
        for g in blocks[m]:
            D = low(g)
            best = subsets_table(g, D)
            for u in range(m):
                old = [(v + u) % m for v in range(m)]              # vertex v of h is vertex old[v] of g
                h = [0] * m
                for v, w in combinations(range(m), 2):
                    if g[old[v]] >> old[w] & 1:
                        join(h, v, w)
                for s in range(A + 1):
                    for X in combinations(range(1, m), s):
                        i = best[D & ~(1 << u) & ~union(1 << old[x] for x in X)]
                        if i + s <= A and seen.add(h, [1] + [2 * (v in X) for v in range(1, m)]):
                            places.append((h, X, i))
    return places


def rooted(blocks, A):
    """All connected chordless graphs K with root 0, n >= 2 vertices and a_0(K) = value <= A: a list for every (n, value).

    If 0 is a cut vertex, K consists of two smaller graphs with the same root. Otherwise 0 lies in one block. If this is
    an edge, the rest is a graph with one vertex less. If not, smaller graphs K_x hang at some of the other vertices x of
    the block. For all these smaller graphs a_x(K_x) is at least 1 and at most A. There is nothing with more than 8A - 4
    vertices: this follows from Theorem 2 if a triangle is attached to the root. The lists go two steps further.
    """
    places = block_places(blocks, A)
    values = range(1, A + 1)
    found = {(2, 1): [[2, 1]]}
    for n in range(3, 8 * A - 1):
        new = Collection()

        def take(k):
            if independent(k, low(k) & ~1) <= A:
                new.add(k, [1] + [0] * (len(k) - 1))

        for a in values:
            for k in found.get((n - 1, a), []):
                take(glued([2, 1], [(1, k)]))
        for n1 in range(2, n):
            for a1, a2 in product(values, values):
                if a1 + a2 <= A:
                    for k1, k2 in product(found.get((n1, a1), []), found.get((n + 1 - n1, a2), [])):
                        take(glued(k1, [(0, k2)]))
        for h, X, i in places:
            for orders in sums(n - len(h), len(X)):
                for a in product(values, repeat=len(X)):
                    if i + sum(a) <= A:
                        for choice in product(*(found.get((j + 1, b), []) for j, b in zip(orders, a))):
                            take(glued(h, list(zip(X, choice))))
        for k in new.graphs:
            a = independent(k, low(k) & ~1)
            require(a >= 1, 'a rooted graph with a = 0:', k)
            found.setdefault((n, a), []).append(k)
    require(max(n for n, _ in found) <= 8 * A - 4, 'a rooted graph is too large')
    return found


def complete(blocks, A):
    """The numbers of connected chordless graphs with n vertices and a(H) = value <= A, for all n.

    A graph with a cut vertex x consists of two rooted graphs with the common root x. Both have a_x >= 1, and the sum of
    the two numbers is at most a(H). The blocks of such a graph have at most 4A - 4 vertices: every path of Lemma 7
    with t vertices leads to at least t/2 independent vertices, there are c <= A paths, and |N| <= 2c - 4.
    """
    require(max(blocks) >= 4 * A - 4, 'the list of blocks is too short')
    parts = rooted(blocks, A - 1)
    found = Collection()
    found.add([0])
    found.add([2, 1])
    for m in blocks:
        for g in blocks[m]:
            found.add(g)
    for (n1, a1), (n2, a2) in product(parts, parts):
        if a1 + a2 <= A and (n1, a1) <= (n2, a2):
            for k1, k2 in product(parts[n1, a1], parts[n2, a2]):
                h = glued(k1, [(0, k2)])
                if independent(h, low(h)) <= A:
                    found.add(h)
    count = {}
    for g in found.graphs:
        value = independent(g, low(g))
        if value <= A:
            count[value, len(g)] = count.get((value, len(g)), 0) + 1
    return count


# Part 4: the graphs of Proposition 3

def trees(k):
    """All trees with k leaves whose other vertices have degree 3."""
    found = [[2, 1]]
    for _ in range(k - 2):
        new = Collection()
        for t in found:
            for x in range(len(t)):
                for y in bits(t[x] >> x << x):                     # put a new vertex on the edge xy and a leaf at it
                    n, s = len(t), t + [0, 0]
                    s[x] ^= 1 << y
                    s[y] ^= 1 << x
                    for v, w in ((x, n), (y, n), (n, n + 1)):
                        join(s, v, w)
                    new.add(s)
        found = new.graphs
    return found


def replaced(t):
    """The graph G_T for the tree t, and its tree edges."""
    g, ends = [], []
    for x in range(len(t)):
        n = len(g)
        if size(t[x]) == 3:
            g += [0] * 5
            for v, w in product((n, n + 1), (n + 2, n + 3, n + 4)):
                join(g, v, w)
            ends.append([n + 2, n + 3, n + 4])
        else:
            g += [0] * 3
            for v, w in combinations((n, n + 1, n + 2), 2):
                join(g, v, w)
            ends.append([n])
    tree_edges = [(ends[x].pop(), ends[y].pop()) for x in range(len(t)) for y in bits(t[x] >> x << x)]
    for v, w in tree_edges:
        join(g, v, w)
    return g, tree_edges


def without(g, v, w=None):
    """g without the vertex v. If w is given, it gets the neighbors of v: this contracts the edge vw."""
    name = [x - (x > v) for x in range(len(g))]
    h = [0] * (len(g) - 1)
    for x in range(len(g)):
        for y in bits(g[x] >> x << x):
            if v not in (x, y):
                join(h, name[x], name[y])
            elif w is not None and w not in (x, y):
                join(h, name[w], name[x + y - v])
    return h


def proposition(k):
    """How many graphs belong to k in parts (a) and (b) of Proposition 3?"""
    first, second = Collection(), Collection()
    for t in trees(k):
        g, tree_edges = replaced(t)
        first.add(g)
        for v in bits(low(g)):
            second.add(without(g, v))
        for v, w in tree_edges:
            second.add(without(g, v, w))
    for found, n in ((first, 8 * k - 10), (second, 8 * k - 11)):
        require(all(len(g) == n and independent(g, low(g)) == k for g in found.graphs), 'Proposition 3 for k =', k)
    return len(first.graphs), len(second.graphs)


def main():
    A = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    require(A in (3, 4), 'the argument has to be 3 or 4')
    M = {3: 10, 4: 12}[A]

    print('1. 2-connected chordless graphs')
    blocks = two_connected(M)
    numbers = [len(blocks[m]) for m in range(3, M + 1)]
    require(numbers == [1, 1, 2, 3, 6, 12, 28, 68, 184, 526][:M - 2], 'numbers of blocks:', numbers)
    print('  numbers for 3, ..., %d vertices: %s, together %d' % (M, ', '.join(map(str, numbers)), sum(numbers)))
    print('  Theorem 6 and Lemma 7 hold for them, and Lemma 8 for all %d pairs (B, X)' % check_blocks(blocks))

    print('2. Smallest a(H) if all blocks have at most %d vertices' % M)
    result = smallest(blocks, 60)
    require(result[3] == 1 and all(result[n] == (n + 17) // 8 for n in range(4, 61)), 'smallest a(H):', result)
    print('  it is (n+10)/8, rounded up, for n = 4, ..., 60')

    print('3. All connected chordless graphs with a(H) <= %d' % A, flush=True)
    count = complete(blocks, A)
    for value in range(1, A + 1):
        row = {n: c for (v, n), c in sorted(count.items()) if v == value}
        print('  a = %d, number of vertices and number of graphs: %s'
              % (value, ', '.join('%d: %d' % entry for entry in row.items())))
        require(value == 1 or max(row) == 8 * value - 10, 'largest graph with a =', value)
        require(value < 3 or (row[8 * value - 10], row[8 * value - 11]) == proposition(value), 'Proposition 3 for k =', value)

    print('4. Graphs of Proposition 3')
    found = {k: proposition(k) for k in range(3, 8)}
    require(found == {3: (1, 2), 4: (1, 3), 5: (1, 5), 6: (2, 9), 7: (2, 17)}, 'numbers of graphs:', found)
    for k, (x, y) in found.items():
        print('  k = %d: %d with %d vertices, %d with %d vertices' % (k, x, 8 * k - 10, y, 8 * k - 11))

    print('5. Numbers in the proof of Corollary 5')
    for t in range(1, 201):
        require((8 * t - 1 + 17) // 8 == t + 2, 't + 2 independent vertices for t =', t)
        for k in range(1, 201):
            n = (10 * t - 1) * (k - 1) + 8 * t - 1
            require(t > 4 or n > {1: 4 * k, 2: 4 * k, 3: 8 * k + 5, 4: 11 * k + 7}[t], 'k, t =', k, t)
    print('  right for all k and t up to 200')
    print('CONFIRMED')


if __name__ == '__main__':
    main()
