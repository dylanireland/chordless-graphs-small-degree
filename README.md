# Independent vertices of small degree in chordless graphs

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.10742](https://hexagonmath.org/2612.10742).

In 2020 B. Elliott, R. J. Gould and K. Hirohata conjectured that a connected graph with n vertices in which no
cycle has a chord always contains n/6 independent vertices of degree at most 2 [1]. The paper in this
repository, [paper.tex](paper.tex), shows that this is false and finds the right number: (n+10)/8, rounded up.

## The question

A graph consists of points, called vertices, and of edges that join some pairs of them. A cycle is a closed
tour along edges that visits no vertex twice. A chord is a shortcut: an edge between two vertices of the cycle
that do not follow each other on the tour. The graphs in question have no cycle with a chord. They are called
chordless.

The degree of a vertex is the number of its edges. Choose as many vertices of degree at most 2 as you can, but no
two of them may be joined by an edge. This is what independent means. How many can one always choose if the graph is
connected and has n vertices? The conjecture says: at least n/6.

## A counterexample

<p align="center">
  <img src="counterexample.svg" width="640" alt="Four copies of the graph K_{2,3} and six triangles, joined by nine thick edges in the form of a tree. The twelve white vertices have degree 2, the 26 black ones have degree 3.">
</p>

This graph has 38 vertices. The thick edges are the only connections between its ten pieces, and there is no way
back over them on another route. So every cycle stays inside one piece, and there it has no chord. The black
vertices have degree 3. The 12 white vertices have degree 2, and they come in 6 adjacent pairs, so one can choose
only 6 of them. But 38/6 is larger than 6.

Without one of the white vertices the graph has 37 vertices, and one can still choose only 6. No connected
chordless graph with fewer vertices contradicts the conjecture. With 37 vertices there are nine counterexamples,
with 38 vertices there are two.

## The answer

One can always choose at least (n+10)/8 vertices if n is at least 4, also if the graph is not connected. For every
n from 4 on there is a connected chordless graph in which one cannot choose more than this number, rounded up.

| n | n/6, rounded up | right number |
| --- | --- | --- |
| 14 | 3 | 3 |
| 36 | 6 | 6 |
| 37 | 7 | 6 |
| 38 | 7 | 6 |
| 54 | 9 | 8 |
| 1000 | 167 | 127 |

The three authors came to their question from cycles with chords. The paper gives two consequences. If a graph has at
least 8t-17 vertices, where t is at least 3, and the degrees of any t independent vertices add up to at least 2t+1,
then it has a cycle with a chord, and 8t-17 is the smallest number for which this is true. And in their theorem on
many such cycles the number 12t+13 can be replaced by 8t-1.

## The idea of the proof

Cut the graph at its bridges and at its cut vertices, that is, at all edges and vertices whose removal disconnects
it. What is left are the blocks. A theorem of M. D. Plummer from 1968 [2] describes the blocks of chordless graphs
well enough to prove an inequality for each of them. Two kinds of blocks reach it exactly if they are attached as in
the picture: the triangle, and the graph K_{2,3}, in which each of two vertices is joined to each of three others. A
simple count puts the inequalities for all blocks together.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes about half a minute. The last line has to be
CONFIRMED. The program knows only the definitions. It checks the eleven counterexamples in
[examples.json](examples.json), makes a list of all chordless graphs with up to 9 vertices and of all connected ones
with 10 vertices, and tests the bound and the counting formula of the paper for them.

    python3 second_check.py

This takes a few seconds, shares no code with the first program and puts graphs together from their blocks. With
`python3 second_check.py 4` it takes about a minute and also lists all connected chordless graphs in which one can
choose at most 4 vertices. The largest one has 22 vertices, as the paper says. Both programs run on GitHub after
every change. That the statements hold for every n rests on the proof, which does not use them.

## Earlier work

- B. Elliott, R. J. Gould and K. Hirohata [1] proved that one can always choose n/12 vertices, used this for a theorem
  on disjoint cycles with chords, and stated the conjecture.
- R. J. Gould, K. Hirohata and A. Keller Rorabaugh showed the first consequence above for t = 3 [3] and t = 4 [4].
  Figure 1 of [4] is the graph with 14 vertices that one gets from one K_{2,3} and three triangles in the same way as
  in the picture. The counterexamples continue this pattern.
- The structure of the blocks was found by G. A. Dirac [5] and by M. D. Plummer [2]. The paper uses the form of the
  theorem that is given by P. Aboulker, M. Radovanović, N. Trotignon and K. Vušković [6].
- J. G. Oxley [7] proved in 1981 that a block with v vertices and e edges, where e is at least 4, has at least
  e - v + 2 vertices of this kind. The count for one block in the paper also follows from this.

How the work was made is stated in the Acknowledgments of the paper.

## References

1. B. Elliott, R. J. Gould and K. Hirohata, [On degree sum conditions and vertex-disjoint chorded
   cycles](https://arxiv.org/abs/1911.08686), *Graphs and Combinatorics* 36 (2020), 1927-1945. Conjecture 1.
2. M. D. Plummer, [On minimal blocks](https://doi.org/10.1090/S0002-9947-1968-0228369-8), *Transactions of the American
   Mathematical Society* 134 (1968), 85-94.
3. R. J. Gould, K. Hirohata and A. Keller Rorabaugh, [On independent triples and vertex-disjoint chorded cycles in
   graphs](https://ajc.maths.uq.edu.au/pdf/77/ajc_v77_p355.pdf), *Australasian Journal of Combinatorics* 77 (2020),
   355-372.
4. R. J. Gould, K. Hirohata and A. Keller Rorabaugh, [On vertex-disjoint chorded cycles and degree sum
   conditions](https://doi.org/10.61091/jcmcc120-07), *Journal of Combinatorial Mathematics and Combinatorial Computing*
   120 (2024), 75-90.
5. G. A. Dirac, [Minimally 2-connected graphs](https://doi.org/10.1515/crll.1967.228.204), *Journal für die reine und
   angewandte Mathematik* 228 (1967), 204-216.
6. P. Aboulker, M. Radovanović, N. Trotignon and K. Vušković, [Graphs that do not contain a cycle with a node that has at
   least two neighbors on it](https://arxiv.org/abs/1309.1841), *SIAM Journal on Discrete Mathematics* 26 (2012),
   1510-1531. Theorem 2.9.
7. J. G. Oxley, [On connectivity in matroids and graphs](https://doi.org/10.1090/S0002-9947-1981-0607106-5),
   *Transactions of the American Mathematical Society* 265 (1981), 47-58. Corollaries 2.11 and 2.12.

The paper has the full list of references.

## License and citation

Programs: MIT License. Paper, picture and text: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
